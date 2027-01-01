"""Cross-check headline results from the released tables and the source grids."""
import csv
import hashlib
import json
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from apple import paired_hours
from costs import features, fit_scores, prior_value, triage
from study import DATA, OUT, read_strawberries


def rows(name, folder=OUT, **filters):
    with (folder / (name + ".csv")).open() as f:
        return [r for r in csv.DictReader(f) if all(r[k] == str(v) for k, v in filters.items())]


class ExtensionChecks(unittest.TestCase):
    def test_apple_pairing_and_channel_decisions(self):
        self.assertEqual(hashlib.sha256((DATA / "apple.csv").read_bytes()).hexdigest(),
                         "01de8540f1b7e5e81c5d579e26d96dab3d34572c8b5bc554669edb08addb8e08")
        x, ids = paired_hours()
        self.assertEqual(x.shape, (916, 6, 10))
        self.assertEqual(np.unique(ids, return_counts=True)[1].tolist(), [114, 135, 92, 575])
        for rule, n in (("any", 1), ("majority", 3)):
            a, b = [((block > 2).sum(2) >= n).sum(1) >= 3 for block in np.split(x, 2, 2)]
            r, = rows("apple_channels", trial="all", rule=rule, cutoff_c=2)
            self.assertEqual((int(r["air_only"]), int(r["surface_only"])), ((a & ~b).sum(), (b & ~a).sum()))
            self.assertEqual(np.sum(a != b), 16 if n == 1 else 33)

    def test_access_totals_and_denominators(self):
        table = rows("farm_access", DATA)
        for key in ("households", "head_owns_mobile", "members", "subscribers", "subscribers_head_without_mobile"):
            self.assertEqual(sum(int(r[key]) for r in table[:-1]), int(table[-1][key]))
        self.assertEqual([int(table[-1][k]) for k in ("households", "subscribers", "subscribers_head_without_mobile")],
                         [1105, 465, 111])
        self.assertAlmostEqual(float(table[3]["head_owns_mobile_pct"]) - float(table[0]["head_owns_mobile_pct"]),
                               (79/96 - 227/368)*100, places=2)

    def test_receipts_cutoffs_and_matching_database(self):
        records = read_strawberries()
        db = json.loads((OUT / "receipts/sqlite.json").read_text())
        audit = (OUT / "hourly_audit.csv").read_text().splitlines()[1:]
        receipts = rows("decision_receipts")
        self.assertEqual(len(set((r["shipment"], r["start_min"]) for r in receipts)), 467)
        for r, case, raw in zip(receipts, db["cases"], audit, strict=True):
            start = int(r["start_min"]) // 10
            trace = records[r["shipment"]][start:start+6]
            self.assertEqual(raw.split(",")[:2], [r["shipment"], r["start_min"]])
            self.assertEqual(case["digest"], "0x" + hashlib.sha256(raw.encode()).hexdigest())
            self.assertEqual(int(r["released"]), case["credit"])
            self.assertEqual(sum(int(r[k]) for k in ("released", "held", "deducted")), 100000)
            for rule, rank in (("any", 1), ("majority", 5)):
                cutoff = float(r[rule + "_cutoff_c"])
                flags = lambda c: sum(sum(v > c for v in t) >= rank for t in trace) >= 3
                self.assertFalse(flags(cutoff))
                self.assertTrue(flags(np.nextafter(cutoff, -np.inf)))
                self.assertEqual(int(r[rule + "_flag"]), flags(4))
        r, = rows("decision_receipts", shipment="S3", start_min=1800)
        self.assertEqual((r["any_reversed_if_omitted"], r["any_cutoff_c"], r["majority_cutoff_c"]),
                         ("Front_Top", "4.1", "2.2"))

    def test_aggregation_and_placement(self):
        for r in rows("selection"):
            folds = rows("selection_folds", k=r["k"], rule=r["rule"])
            for aim, key in [("fewest", "heldout_min_strategy"), ("most", "heldout_max_strategy")]:
                chosen = [c for c in folds if c["aim"] == aim]
                self.assertEqual(len({c["held_out"] for c in chosen}), 5)
                self.assertEqual(sum(int(c["test_flags"]) for c in chosen), int(r[key]))
                self.assertEqual(sum(int(c["test_hours"]) for c in chosen), 467)
                self.assertLessEqual(int(r["hindsight_record_min"]), int(r[key]))
                self.assertGreaterEqual(int(r["hindsight_record_max"]), int(r[key]))
        single, = rows("selection", rule="any", k=1)
        self.assertEqual([int(single[k]) for k in ("fixed_min", "fixed_max", "hindsight_hour_min",
                                                  "hindsight_hour_max", "heldout_min_strategy",
                                                  "heldout_max_strategy")], [14, 88, 14, 186, 17, 21])

    def test_costs_are_per_record(self):
        values = rows("invoice_cost", required_hours=6, penalty=0.2)
        for r in values:
            baseline, = [q for q in values if q["rule"] == r["rule"] and q["scope"] == r["scope"]
                         and q["sensors"] == "1"]
            def charge(q):
                return int(q["charged"]) * 2000 / (int(q["records"]) * int(q["layouts"]))
            net = charge(baseline) - charge(r) - (int(r["sensors"]) - 1) * 169.99 / 10
            self.assertAlmostEqual(net, float(r["net_change_vs_one_usd"]), places=6)
        self.assertEqual({(r["scope"], r["rule"]): round(float(r["net_change_vs_one_usd"]), 2)
                          for r in values if r["sensors"] == "9"},
                         {("all", "any"): -847.10, ("all", "majority"): 352.90,
                          ("first48", "any"): -491.55, ("first48", "majority"): -91.55})

    def test_review_bounds(self):
        for r in rows("outage_burden"):
            self.assertEqual(sum(int(r[k]) for k in ("review", "clear", "deduct")), int(r["cases"]))
            self.assertAlmostEqual(float(r["mean_held_full"]), 5 * float(r["mean_held_disputed"]), places=5)
            if int(r["channels_missing"]) == 9:
                self.assertEqual(int(r["review"]), 467)
        self.assertEqual([int(r["review"]) for r in rows("outage_burden", channels_missing=1,
                                                        policy="review_if_unresolved")], [2644, 25])

    def test_no_access_to_current_hidden_position(self):
        x = np.random.default_rng(4).uniform(0, 3, (90, 6, 9))
        ids = np.repeat(["a", "b", "c"], 30)
        x[::5, :, 0] = 5
        before = fit_scores(x, ids)[3][:30]
        old = features(x, 0)
        x[ids == "a", :, 0] = 10
        np.testing.assert_array_equal(old, features(x, 0))
        np.testing.assert_allclose(before, fit_scores(x, ids)[3][:30])

    def test_lag_respects_clock_and_series(self):
        blocks = np.arange(5 * 54).reshape(5, 6, 9)
        ids = np.array(["a", "a", "a", "b", "b"])
        minutes = np.array([0, 60, 180, 240, 300])
        for lag, tick in ((60, 0), (10, 5)):
            values = prior_value(blocks, ids, minutes, lag).reshape(9, 5).T
            self.assertTrue(np.isnan(values[[0, 2, 3]]).all())
            np.testing.assert_array_equal(values[[1, 4]], blocks[[0, 3], tick, :])

    def test_equal_cost_ties_and_abstention(self):
        flags, review = triage(np.array([0., .25, .5, .75, 1.]), 1, 1, .25)
        self.assertEqual(flags.tolist(), [False, False, False, True, True])
        self.assertEqual(review.tolist(), [False, False, True, False, False])
        self.assertFalse(triage(np.array([.75]), 5, 1)[0][0])
        self.assertTrue(triage(np.array([.25]), 1, 5)[0][0])

    def test_decisions_and_referrals_from_scores(self):
        cases = rows("outage_scores")
        self.assertEqual(len(cases), 4203)
        for key, method, counts in [("review_history60_equal_fee_010", "history_logistic_60", [93, 10, 13]),
                                    ("refer_warm_history_60", "review_warm_history_60", [153, 0, 11])]:
            ref, extra, missed = 0, 0, 0
            for r in cases:
                if int(r[key]):
                    ref += 1
                    continue
                y = int(r["reference"])
                flag = float(r["history60_score"]) > .5 if method.startswith("history") else int(r["decisive_peers"])
                extra += int(flag and not y)
                missed += int(y and not flag)
            self.assertEqual([ref, extra, missed], counts)
            row, = rows("cost_policies", group="all", extra_cost=1, miss_cost=1, review_fee=0.1, method=method)
            self.assertEqual([int(row[k]) for k in ("referrals", "extra", "missed")], counts)
            self.assertAlmostEqual(float(row["total_if_5pct_symmetric_review_error"]), extra + missed + ref * .15)
