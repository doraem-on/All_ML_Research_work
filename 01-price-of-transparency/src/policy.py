"""Inquiry, triage and an auditable bridge to a local Solidity ledger."""
from hashlib import sha256
from itertools import combinations
import json

import numpy as np

from study import OUT, SENSORS, bounds, decision, groups, write

# Whole hours from Table 2 of Abdella et al. (2021). Start alignment is assumed.
DURATIONS = {"S1": 153, "S2": 49, "S3": 153, "S4": 132, "S5": 158, "S6": 100}


def sensitivity(x, labels, offsets):
    any_hot = decision(x)
    majority = decision(x, rule="majority")
    solo = np.stack([decision(x[:, :, j:j+1]) for j in range(9)], axis=1)
    votes = solo.sum(axis=1)
    times = [("all", np.ones(len(x), dtype=bool)), ("first24", offsets < 1440),
             ("first48", offsets < 2880), ("after24", offsets >= 1440),
             ("descriptor", offsets < np.array([DURATIONS[s] * 60 for s in labels]))]
    rows = []
    for name, use in times:
        for group, m in groups(labels):
            valid = m & use
            v = votes[valid]
            rows.append(dict(scope=name, group=group, hours=valid.sum(), any_flags=any_hot[valid].sum(),
                             majority_flags=majority[valid].sum(), location_flags=v.sum(),
                             mixed=((v > 0) & (v < 9)).sum(), split_pairs=(v * (9 - v)).sum(),
                             possible_pairs=36 * len(v), different_rules=(any_hot[valid] != majority[valid]).sum()))
    write("time_sensitivity", rows)

    # Compare robustness between journeys without treating neighboring hours as independent.
    invoices = []
    for scope, use in times:
        for rule, flags in [("any", any_hot), ("majority", majority)]:
            for h in [1, 3, 6, 12, 24]:
                counts = [int(flags[m & use].sum()) for name, m in groups(labels)
                          if name != "all" and (m & use).sum() >= h]
                invoices.append(dict(scope=scope, rule=rule, minimum_flagged_hours=h,
                                     eligible_records=len(counts), charged_records=sum(v >= h for v in counts)))
    write("per_record", invoices)
    rows = []
    for held, m in groups(labels):
        for margin in [0, 0.2, 0.6]:
            deduct, _ = bounds(x[m], margin, rule="majority")
            _, possibly = bounds(x[m], margin, rule="any")
            rows.append(dict(group=held, margin=margin, hours=m.sum(), automatic_deductions=deduct.sum(),
                             paid_in_full=(~possibly).sum(), reviews=(possibly & ~deduct).sum(),
                             any_flags_in_review=(any_hot[m] & ~deduct).sum()))
    write("policy", rows)

    ballots = (x > 4).sum(axis=-1)
    write("hourly_audit", (dict(shipment=s, start_min=o, single_position_flags=votes[i],
                                any_flag=int(any_hot[i]), majority_flag=int(majority[i]),
                                **{f"hot_at_{j*10}m": n for j, n in enumerate(ballots[i])})
                           for i, (s, o) in enumerate(zip(labels, offsets))))
    layouts = []
    for rule in ("any", "majority"):
        ref = decision(x, rule=rule)
        for k in range(1, 10):
            choices = list(combinations(range(9), k))
            preds = np.column_stack([decision(x[:, :, c], rule=rule) for c in choices])
            for mode in ("matched_hours", "equal_series"):
                weights = np.ones(len(x)) if mode == "matched_hours" else np.array(
                    [1 / np.sum(labels == sid) for sid in labels])
                layouts.append(dict(weighting=mode, rule=rule, k=k, choices=len(choices),
                                    rate=np.average(preds.mean(axis=1), weights=weights),
                                    disagreement=np.average((preds != ref[:, None]).mean(axis=1), weights=weights)))
    write("all_sizes", layouts)


def scenarios():
    # Deliberately stylized invoices. No interest rate or party assignment inferred from a sensor.
    rows = []
    for days in (1, 7, 30):
        for rate in (0, .12, .24):
            for held in (20000, 100000):
                rows.append(dict(held=held, delay_days=days, annual_rate=rate, cash_now=100000-held,
                                 simple_cost=held*days*rate/365))
    write("liquidity_scenarios", rows)
    rows = []
    for custody in ("grower", "carrier", "unknown"):
        for mode in ("shipment", "affected_lot", "custody_checked"):
            # Five equal 20,000-unit lots. Only the first has a contested event.
            charges = [4000] * 5 if mode == "shipment" else [4000, 0, 0, 0, 0]
            held, carrier = 0, 0
            if mode == "custody_checked" and custody != "grower":
                charges[0] = 0
                if custody == "unknown":
                    held = 4000
                else:
                    carrier = 4000
            rows.append(dict(responsible_party_assumed=custody, policy=mode, first_lot=charges[0],
                             other_lots=sum(charges[1:]), carrier=carrier, held_for_review=held,
                             total_debited=sum(charges)+carrier))
    write("pooling_scenarios", rows)
    write("bonus_scenarios", (dict(bonus=5000, assumed_pass_through=rate, recipients=5,
                                   receipt_per_grower=1000*rate, unreconciled=5000*(1-rate))
                              for rate in (0, .5, 1)))


def example_records(x, labels, offsets):
    """Export a few actual processed windows for an EVM integration test."""
    folder = OUT / "receipts"
    folder.mkdir(exist_ok=True)

    def emit(name, obj):
        raw = (json.dumps(obj, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
        (folder / (name + ".json")).write_bytes(raw)
        return sha256(raw).hexdigest()

    terms = emit("terms", dict(positions=SENSORS, minutes=[0, 10, 20, 30, 40, 50],
                  rule="If any and strict majority agree, use their shared outcome. Else review.",
                  hot="strictly above 4 Celsius", minimum_hot_ticks=3, margin=0,
                  missing="Review if any scheduled position is missing in this example.",
                  gross=100000, disputed=20000, submit_seconds=86400, review_end_seconds=172800))
    a, b = decision(x), decision(x, rule="majority")
    examples = [("pass", ~a, "Observed"), ("deduct", b, "Observed"),
                ("split", a & ~b, "Uncertain"), ("gap", a & ~b, "Missing")]
    for name, selection, kind in examples:
        i = int(np.flatnonzero(selection)[0])
        trace = x[i].tolist()
        if kind == "Missing":
            for row in trace:
                row[0] = None
        emit(name, dict(shipment=str(labels[i]), start_min=int(offsets[i]), trace=trace,
                        terms_sha256="0x"+terms, evidence_kind=kind,
                        breach=False if kind == "Missing" else bool(a[i]),
                        note="Processed release used as observed input in simulation. Gap masks Front_Top. "
                             "A provisional flag has no authority to finalize a disputed invoice."))
