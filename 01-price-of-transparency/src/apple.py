"""Compare matched measurement types in the four commercial cooling tests."""
import csv
from itertools import product
import numpy as np
from study import DATA, RULES, decision, groups, write


def paired_hours():
    series = {}
    with (DATA / "apple.csv").open() as f:
        rows = csv.reader(f)
        assert next(rows) == ["series", "time_min", *(p + d for p in ("air_", "surface_") for d in "BEGHI")]
        for trial, minute, *values in rows:
            seq = series.setdefault(trial, [])
            assert int(minute) == len(seq) * 10
            seq.append([float(v) if v else np.nan for v in values])
    frames, labels = [], []
    for trial, obs in series.items():
        blocks = np.asarray(obs).reshape(-1, 6, 10)
        assert np.array_equal(np.isnan(blocks[:, :, :5]), np.isnan(blocks[:, :, 5:]))
        valid = np.isfinite(blocks).all(axis=(1, 2))
        frames.extend(blocks[valid])
        labels.extend([trial] * int(valid.sum()))
    return np.stack(frames), np.asarray(labels)


def main():
    blocks, labels = paired_hours()
    summary = []
    for cutoff, rule in product([1, 1.5, 2, 2.5, 3, 4], RULES):
        air = decision(blocks[:, :, :5], cutoff, rule)
        fruit = decision(blocks[:, :, 5:], cutoff, rule)
        for trial, m in groups(labels):
            a, f = air[m], fruit[m]
            summary.append(dict(trial=trial, cutoff_c=cutoff, rule=rule, hours=m.sum(),
                                both=(a & f).sum(), neither=(~a & ~f).sum(),
                                air_only=(a & ~f).sum(), surface_only=(~a & f).sum(),
                                disagree=(a != f).sum(), share_different=(a != f).mean()))
    write("apple_channels", summary)


if __name__ == "__main__":
    main()
