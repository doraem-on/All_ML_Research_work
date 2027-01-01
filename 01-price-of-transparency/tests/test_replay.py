import csv
import hashlib
import json
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from study import DATA, OUT, bounds, citrus_days, decision, read_strawberries
from models import holdout
from build_dashboard import complete_windows


def table(name):
    with (OUT / f"{name}.csv").open() as f:
        return list(csv.DictReader(f))


class ReplayTests(unittest.TestCase):
    def test_strict_cutoff_and_inclusive_time(self):
        x = np.full((6, 9), 4.)
        self.assertFalse(decision(x))
        x[:2, 0] += .1
        self.assertFalse(decision(x))
        x[4, 0] += .1
        self.assertTrue(decision(x))
        self.assertFalse(decision(x, rule="majority"))

    def test_tie_and_rotating_hot_spot(self):
        x = np.array([[5., 1.], [1., 5.], [1., 1.], [1., 1.]])
        self.assertTrue(decision(x))
        self.assertFalse(decision(x, rule="majority"))
        self.assertFalse(decision(x[:, :1]))
        self.assertFalse(decision(x[:, 1:]))

    def test_no_silent_imputation(self):
        x = np.full((6, 9), np.nan)
        with self.assertRaises(ValueError):
            decision(x)
        self.assertEqual(bounds(x), (False, True))
        x[:, 1] = 5
        self.assertEqual(bounds(x), (True, True))
        self.assertEqual(bounds(x, rule="majority"), (False, True))

    def test_uncertainty_and_monotonicity(self):
        x = np.random.default_rng(7).uniform(0, 8, (200, 6, 9))
        for rule in ("any", "majority"):
            lo, hi = bounds(x, .6, rule=rule)
            actual = decision(x, rule=rule)
            self.assertTrue((lo <= actual).all() and (actual <= hi).all())
        self.assertTrue((decision(x[:, :, :3]) <= decision(x)).all())

    def test_no_training_on_held_target(self):
        x = np.random.default_rng(17).normal(size=(12, 6, 9))
        ids = np.repeat(["a", "b", "c"], 4)
        y = holdout(x, ids, 1)
        x[ids == "a", :, 1] += 1000
        np.testing.assert_allclose(holdout(x, ids, 1)[:4], y[:4])

    def test_csv_hash_and_coverage(self):
        self.assertEqual(hashlib.sha256((DATA / "strawberry.csv").read_bytes()).hexdigest(),
                         "ff667978d0d1dc0a36cf7ec57d8647daaa6ae95ddb1d0c859d4eae89edc5d0f1")
        actual = read_strawberries()
        self.assertEqual(sum(np.isfinite(a).sum() for a in actual.values()), 68706)
        self.assertEqual(citrus_days()[0].shape, (108, 48, 6))

    def test_independent_count(self):
        # Check tick-level logic independently, without NumPy or the decision function.
        blocks = complete_windows(DATA / "strawberry.csv")
        self.assertEqual(sum(map(len, blocks.values())), 467)
        counts = [0, 0, 0]
        for rows in read_strawberries().values():
            for start in range(0, len(rows)-5, 6):
                block = rows[start:start+6]
                if not np.isfinite(block).all():
                    continue
                counts[0] += sum(max(row) > 4 for row in block) >= 3
                counts[1] += sum(sorted(row)[4] > 4 for row in block) >= 3
                counts[2] += sum(sum(t > 4 for t in col) >= 3 for col in zip(*block))
        self.assertEqual(counts, [186, 14, 400])
        self.assertEqual(sum(int(row["any_flag"]) for row in table("hourly_audit")), counts[0])

    def test_mask_reconciliation(self):
        rows = table("masked_hours")
        self.assertEqual(len(rows), 467*9)
        self.assertEqual(sum(r["ridge"] != r["benchmark"] for r in rows), 219)
        self.assertEqual(sum(r["median"] != r["benchmark"] for r in rows), 115)
        self.assertTrue(all(r["review"] == "1" or r["benchmark"] == r["ignore"] for r in rows))
        self.assertTrue(all(r["ignore"] == r["median"] for r in rows))

    def test_receipts(self):
        path = OUT / "receipts"
        digest = hashlib.sha256((path / "terms.json").read_bytes()).hexdigest()
        grids = read_strawberries()
        for name in ["pass", "deduct", "split", "gap"]:
            r = json.loads((path / f"{name}.json").read_text())
            self.assertEqual(r["terms_sha256"], "0x"+digest)
            x = np.array(r["trace"], dtype=float)
            index = r["start_min"] // 10
            source = grids[r["shipment"]][index:index+6].copy()
            if name == "gap":
                source[:, 0] = np.nan
                self.assertEqual(r["evidence_kind"], "Missing")
            else:
                self.assertEqual(bool(decision(x)), r["breach"])
                self.assertEqual(decision(x) != decision(x, rule="majority"), name == "split")
            np.testing.assert_allclose(source, x, equal_nan=True)


if __name__ == "__main__":
    unittest.main()
