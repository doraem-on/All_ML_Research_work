"""Paired replays of the same time blocks. All invoices are hypothetical."""
from pathlib import Path
import csv
import hashlib
import itertools as it

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data", ROOT / "results"
OUT.mkdir(exist_ok=True)
SENSORS = [f"{a}_{b}" for a in ("Front", "Middle", "Rear") for b in ("Top", "Middle", "Bottom")]
RULES = ("any", "majority")


def write(name, rows):
    rows = list(rows)
    with (OUT / (name + ".csv")).open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: round(float(v), 8) if isinstance(v, (np.floating, float)) else v
                             for k, v in row.items()})


def decision(x, threshold=4, rule="any"):
    """Shape (..., time, positions). Require at least half of sampled ticks."""
    if rule not in RULES or not x.shape[-1] or not x.shape[-2] or np.isnan(x).any():
        raise ValueError("Choose a valid rule and resolve missing values explicitly")
    hot = (x > threshold).sum(axis=-1)
    ticks = hot > (0 if rule == "any" else x.shape[-1] // 2)
    return 2 * ticks.sum(axis=-1) >= x.shape[-2]


def bounds(x, margin=0, threshold=4, rule="any"):
    """Extremes under unknown missing values and a common sensitivity band."""
    if margin < 0:
        raise ValueError("Negative sensitivity margin")
    lo = decision(np.where(np.isnan(x), -np.inf, x - margin), threshold, rule)
    hi = decision(np.where(np.isnan(x), np.inf, x + margin), threshold, rule)
    return lo, hi


def read_strawberries():
    by_id = {}
    with (DATA / "strawberry.csv").open() as f:
        reader = csv.DictReader(f)
        assert reader.fieldnames == ["shipment", "time_min", *SENSORS]
        for row in reader:
            rows = by_id.setdefault(row["shipment"], [])
            assert int(row["time_min"]) == len(rows) * 10
            rows.append([float(row[s]) if row[s] else np.nan for s in SENSORS])
    assert sorted(by_id) == [f"S{i}" for i in range(1, 7)]
    return {k: np.asarray(v) for k, v in by_id.items()}


def strawberry_hours():
    attrition, missing, blocks, journey, offsets = [], [], [], [], []
    for sid, a in read_strawberries().items():
        hours = a[:len(a) // 6 * 6].reshape(-1, 6, 9)
        n = np.isfinite(hours).sum(axis=(1, 2))
        keep = n == 54
        attrition.append(dict(shipment=sid, rows=len(a), populated_cells=np.isfinite(a).sum(),
                              missing_cells=np.isnan(a).sum(), hours=len(n), complete=keep.sum(),
                              partial=((n > 0) & ~keep).sum(), empty=(n == 0).sum(),
                              trailing_rows=len(a) % 6))
        for rule, margin in it.product(RULES, (0, 0.6)):
            lo, hi = bounds(hours, margin, rule=rule)
            for subset, m in [("complete", keep), ("partial", ~keep & (n > 0)), ("empty", n == 0)]:
                missing.append(dict(shipment=sid, rule=rule, margin=margin, subset=subset,
                                    hours=m.sum(), deduct=(m & lo).sum(), clear=(m & ~hi).sum(),
                                    review=(m & (lo != hi)).sum()))
        blocks.extend(hours[keep])
        journey.extend([sid] * int(keep.sum()))
        offsets.extend(np.flatnonzero(keep) * 60)
    write("coverage", attrition)
    write("observed_gaps", missing)
    return np.asarray(blocks), np.asarray(journey), np.asarray(offsets)


def citrus_days():
    blocks, trials = [], []
    for line in (DATA / "citrus.sha256").read_text().splitlines():
        sha, path = line.split()
        path = ROOT / path
        if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
            raise ValueError(f"Source hash mismatch in {path.name}")
        a = np.loadtxt(path, delimiter=",", skiprows=1)
        assert a.shape == (865, 8) and np.allclose(a[:, 1] * 48, np.arange(865))
        assert np.isfinite(a).all()
        blocks.extend(a[:-1, 2:].reshape(-1, 48, 6))
        trials.extend([path.stem] * 18)
    return np.asarray(blocks), np.asarray(trials)


def groups(labels):
    yield "all", np.ones(len(labels), dtype=bool)
    for sid in np.unique(labels):
        yield sid, labels == sid


def compare(y, ref):
    return dict(replays=y.size, deductions=int(y.sum()), rate=y.mean(),
                extra=int((y & ~ref).sum()), missed=int((~y & ref).sum()),
                mean_credit=100000 - 20000 * y.mean())


def density(x, labels, crop, thresholds):
    n = x.shape[2]
    summary, placements, minimum = [], [], []
    for t, rule in it.product(thresholds, RULES):
        ref = decision(x, t, rule)
        # Hold location choices constant inside a block, then over an entire series.
        for k in sorted(set(range(1, n + 1, 2)) | {n}):
            choices = list(it.combinations(range(n), k))
            y = np.stack([decision(x[:, :, c], t, rule) for c in choices], axis=1)
            for label, m in groups(labels):
                local = y[m]
                discordant = local.any(axis=1) & ~local.all(axis=1)
                summary.append(dict(crop=crop, group=label, threshold=t, rule=rule, k=k,
                                    blocks=int(m.sum()), choices=len(choices),
                                    discordant_blocks=int(discordant.sum()),
                                    **compare(local, ref[m, None])))
            if crop == "strawberry" and t == 4:
                for j, c in enumerate(choices):
                    placements.append(dict(rule=rule, k=k, locations="+".join(SENSORS[i] for i in c),
                                           **compare(y[:, j], ref)))
                # Learn a fixed layout only on OTHER shipments, then test on the held-out one.
                for held in np.unique(labels):
                    train = labels != held
                    errors = (y[train] != ref[train, None]).sum(axis=0)
                    best = int(np.argmin(errors))
                    minimum.append(dict(held=held, rule=rule, k=k,
                                        locations="+".join(SENSORS[i] for i in choices[best]),
                                        train_errors=errors[best], train_blocks=train.sum(),
                                        **compare(y[~train, best], ref[~train])))
    write(crop + "_density", summary)
    if placements:
        write("layouts", placements)
        write("held_out_layouts", minimum)


def sampling(x, labels):
    freq, sensitivity = [], []
    for t, rule in it.product([2, 4, 6, 8], RULES):
        ref = decision(x, t, rule)
        for stride in [1, 2, 3]:
            for phase in range(stride):
                y = decision(x[:, phase::stride], t, rule)
                for sid, m in groups(labels):
                    freq.append(dict(group=sid, threshold=t, rule=rule, interval_min=stride * 10,
                                     offset_min=phase * 10, **compare(y[m], ref[m])))
        for margin in [0, 0.2, 0.5, 0.6, 1.0]:
            lo, hi = bounds(x, margin, t, rule)
            for sid, m in groups(labels):
                sensitivity.append(dict(group=sid, threshold=t, rule=rule, margin=margin, blocks=m.sum(),
                                        automatic_deductions=lo[m].sum(), automatic_clearances=(~hi[m]).sum(),
                                        reviews=(lo[m] != hi[m]).sum(), baseline=ref[m].sum()))
    write("sampling", freq)
    write("uncertainty", sensitivity)


def mango():
    with (DATA / "mango_sample.csv").open() as f:
        rows = list(csv.DictReader(f))
    values = []
    for row in rows:
        def estimate(channel):
            top, bottom = float(row["y_high_px"]), float(row["y_low_px"])
            hot, cool = float(row["high_c"]), float(row["low_c"])
            y = float(row[f"y_{channel}_px"])
            return hot + (cool - hot) * (y - top) / (bottom - top)
        pair = [estimate(c) for c in ["air", "peel"]]
        assert [round(v * 2) / 2 for v in pair] == [float(row[k]) for k in ("air_c", "peel_c")]
        values.append(pair)
    raw = np.array(values)
    table = []
    for label, xy in [("pixel_estimate", raw), ("half_degree", np.round(2 * raw) / 2)]:
        for t in np.arange(20, 28.5, .5):
            air, peel = (xy > t).T
            table.append(dict(method=label, threshold=t, boxes=len(xy),
                              air_flags=air.sum(), peel_flags=peel.sum(), different=(air != peel).sum()))
    write("mango_snapshot", table)


def main():
    from models import reconstruct
    from policy import example_records, scenarios, sensitivity
    x, labels, offsets = strawberry_hours()
    density(x, labels, "strawberry", [2, 4, 6, 8])
    density(*citrus_days(), "citrus", [3, 5, 7])
    sampling(x, labels)
    mango()
    sensitivity(x, labels, offsets)
    scenarios()
    example_records(x, labels, offsets)
    reconstruct(x, labels, offsets)
    print(f"Analysed {len(x)} complete strawberry hours in {len(set(labels))} series and 108 citrus days.")
    return x, labels, offsets


if __name__ == "__main__":
    main()
