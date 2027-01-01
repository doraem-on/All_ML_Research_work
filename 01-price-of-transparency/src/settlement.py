"""Policy counterfactuals at fixed cargo. Separate hourly and one-invoice scenarios."""
from itertools import combinations, product
import numpy as np
from study import OUT, RULES, SENSORS, bounds, decision, write

PRICE_PACK_USD = 169.99  # Elitech LogEt-1, 10 units. See data/README.md.
INVOICE_USD = 10_000


def selection(x, series, offsets):
    summaries, chosen, money = [], [], []
    for rule in RULES:
        base = {}
        for k in range(1, 10):
            layouts = list(combinations(range(9), k))
            y = np.column_stack([decision(x[:, :, c], rule=rule) for c in layouts])
            sums = y.sum(0)
            counts, low, high = [], [], []
            for sid in np.unique(series):
                test = series == sid
                train = y[~test].sum(0)
                n = y[test].sum(0)
                counts.append(n)
                for goal, j, total in [("fewest", train.argmin(), low), ("most", train.argmax(), high)]:
                    total.append(n[j])
                    chosen.append(dict(rule=rule, k=k, held_out=sid, aim=goal,
                                       layout="+".join(SENSORS[i] for i in layouts[j]),
                                       train_flags=train[j], train_hours=(~test).sum(),
                                       test_flags=n[j], test_hours=test.sum()))
            counts = np.stack(counts)
            summaries.append(dict(rule=rule, k=k, layouts=len(layouts), hours=len(x),
                                  uniform_mean=sums.mean(), fixed_min=sums.min(), fixed_max=sums.max(),
                                  heldout_min_strategy=sum(low), heldout_max_strategy=sum(high),
                                  hindsight_record_min=counts.min(1).sum(), hindsight_record_max=counts.max(1).sum(),
                                  hindsight_hour_min=y.all(1).sum(), hindsight_hour_max=y.any(1).sum()))
            for scope, keep in (("all", np.ones(len(x), bool)), ("first48", offsets < 48 * 60)):
                for required, penalty in product((1, 3, 6), (.05, .2)):
                    # Condition on having enough complete hours to be eligible.
                    observed = np.stack([y[keep & (series == sid)].sum(0) for sid in np.unique(series)
                                         if (keep & (series == sid)).sum() >= required])
                    p = (observed >= required).mean()
                    if k == 1:
                        base[scope, required] = p
                    hardware = PRICE_PACK_USD * k / 10
                    change = (base[scope, required] - p) * INVOICE_USD * penalty
                    net = change - PRICE_PACK_USD * (k - 1) / 10
                    money.append(dict(scope=scope, rule=rule, sensors=k, required_hours=required, penalty=penalty,
                                      records=len(observed), layouts=len(layouts), charged=(observed >= required).sum(),
                                      charge_share=p, gross_usd=INVOICE_USD, equipment_usd=hardware,
                                      expected_deduction_usd=p * INVOICE_USD * penalty,
                                      payment_change_vs_one_usd=change, net_change_vs_one_usd=net,
                                      benefit_needed_usd=max(0., -net)))
    write("selection", summaries)
    write("selection_folds", chosen)
    write("invoice_cost", money)


def access(x):
    """What evidence remains decisive when the planned grid has a gap?"""
    rows = []
    for n in (0, 1, 3, 9):
        masks = list(combinations(range(9), n))
        grid = np.repeat(x[None, ...], len(masks), axis=0)
        for i, missing in enumerate(masks):
            grid[i, :, :, missing] = np.nan
        for rule in RULES:
            lo, hi = bounds(grid, rule=rule)
            full = decision(x, rule=rule)
            assert (lo <= full).all() and (full <= hi).all()
            for policy in ("review_any_gap", "review_if_unresolved"):
                pending = np.full(lo.shape, True) if n and policy == "review_any_gap" else lo != hi
                rows.append(dict(rule=rule, channels_missing=n, policy=policy, masks=len(masks),
                                 cases=lo.size, review=pending.sum(), review_share=pending.mean(),
                                 deduct=(lo & ~pending).sum(), clear=(~hi & ~pending).sum(),
                                 mean_held_full=100000 * pending.mean(),
                                 mean_held_disputed=20000 * pending.mean()))
    write("outage_burden", rows)


def cutoff(x, rank):
    """For six ticks, the strict threshold must be below the third largest tick statistic."""
    return np.sort(np.sort(x, axis=2)[:, :, -rank], axis=1)[:, -3]


def receipts(x, series, offsets):
    top, vote = cutoff(x, 1), cutoff(x, 5)
    any_flag, majority = top > 4, vote > 4
    assert np.array_equal(any_flag, decision(x))
    assert np.array_equal(majority, decision(x, rule="majority"))
    pivotal = np.column_stack([decision(np.delete(x, i, axis=-1)) != any_flag for i in range(9)])
    rows = []
    for i, block in enumerate(x):
        hold = any_flag[i] != majority[i]
        rows.append(dict(shipment=series[i], start_min=offsets[i],
                         counts_over_4=" ".join(map(str, (block > 4).sum(1))),
                         any_cutoff_c=top[i], majority_cutoff_c=vote[i],
                         any_flag=int(any_flag[i]), majority_flag=int(majority[i]),
                         any_reversed_if_omitted="+".join(np.array(SENSORS)[pivotal[i]]),
                         released=80000 if any_flag[i] else 100000, held=20000 if hold else 0,
                         deducted=20000 if majority[i] else 0))
    write("decision_receipts", rows)
    i = int(np.flatnonzero(any_flag != majority)[0])
    example = rows[i]
    lines = ["# Why is part of this payment on hold?", "",
             f"Strawberry record **{series[i]}**, starting at elapsed minute **{offsets[i]}**. "
             "This is a simulated invoice based on a published temperature grid.", "",
             f"**Released {example['released']:,} · Held {example['held']:,} · Deducted {example['deducted']:,}** "
             "in accounting units.", "",
             "A sample counts only above 4 °C. Three of the six samples must qualify. "
             "The two clauses disagree, so the disputed 20% awaits review.", "",
             "| Position in °C | +0 min | +10 | +20 | +30 | +40 | +50 |",
             "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for pos, values in zip(SENSORS, x[i].T):
        lines.append("| " + pos.replace("_", " ") + " | " + " | ".join(f"{v:g}" for v in values) + " |")
    lines += ["", f"Only **{example['any_reversed_if_omitted'].replace('_', ' ')}** changes the any-sensor "
              "decision if omitted. Preserve the original record and check that device first.", "",
              f"- **Any sensor.** All six samples qualify. A common fall of at least {top[i]-4:g} °C "
              "would clear the hour.",
              f"- **Five of nine sensors.** No sample qualifies. A common rise of more than {4-vote[i]:g} °C "
              "would trigger the clause.", "",
              "These are sensitivity checks. No correction has been applied.", "",
              "For a challenge, quote the record and elapsed minute above. Request the agreed sensor map, "
              "the calibration record, the handover times and the fruit inspection. A cooperative representative "
              "could deliver this printed receipt to the reviewer. No phone is needed for that proposed route.", "",
              "[Agreed terms](receipts/terms.json) · [Temperature record](receipts/split.json) · "
              "[All 467 calculations](decision_receipts.csv)"]
    (OUT / "example_receipt.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(x, series, offsets):
    selection(x, series, offsets)
    access(x)
    receipts(x, series, offsets)
