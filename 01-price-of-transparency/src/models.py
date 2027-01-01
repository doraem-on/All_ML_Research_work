"""Out-of-shipment prediction and comparison to deterministic evidence bounds."""
import numpy as np
from sklearn.linear_model import Ridge

from study import SENSORS, bounds, compare, decision, groups, write


def holdout(x, labels, col):
    """No label, history or sample from the held-out shipment enters its fit."""
    result = np.full(x.shape[:2], np.nan)
    peers = np.delete(x, col, axis=-1)
    for sid in np.unique(labels):
        test = labels == sid
        train_x = peers[~test].reshape(-1, peers.shape[-1])
        train_y = x[~test, :, col].reshape(-1)
        reg = Ridge(alpha=1.0, solver="svd").fit(train_x, train_y)
        result[test] = reg.predict(peers[test].reshape(-1, peers.shape[-1])).reshape(-1, x.shape[1])
    return result


def reconstruct(x, labels, offsets):
    rng = np.random.default_rng(2027)
    summary, reviews, details = [], [], []
    predictions = [holdout(x, labels, j) for j in range(x.shape[-1])]
    # Same missing entries for every estimator. Isolated dropouts are not blended
    # with full-hour dropouts, which have a different fraction of lost readings.
    for pattern in ["hour", "two_ticks"]:
        masked_rows, all_errors = [], {"median": [], "ridge": []}
        filled_rows = {"ignore": [], "median": [], "ridge": []}
        for j, estimate in enumerate(predictions):
            mask = np.ones(x.shape[:2], dtype=bool)
            if pattern == "two_ticks":
                mask = rng.random(x.shape[:2]).argsort(axis=1) < 2
            hidden = x.copy()
            hidden[:, :, j][mask] = np.nan
            masked_rows.append(hidden)
            filled_rows["ignore"].append(np.where(np.isnan(hidden), -np.inf, hidden))
            for method, values in [("median", np.nanmedian(hidden, axis=-1)), ("ridge", estimate)]:
                filled = hidden.copy()
                filled[:, :, j][mask] = values[mask]
                filled_rows[method].append(filled)
                all_errors[method].append(np.where(mask, values - x[:, :, j], np.nan))
        missing = np.concatenate(masked_rows)
        filled = {name: np.concatenate(arrays) for name, arrays in filled_rows.items()}
        errors = {name: np.concatenate(arrays) for name, arrays in all_errors.items()}
        ids = np.tile(labels, len(SENSORS))
        for rule in ("any", "majority"):
            ref = np.tile(decision(x, rule=rule), len(SENSORS))
            flags = {name: decision(array, rule=rule) for name, array in filled.items()}
            for sid, m in groups(ids):
                for method, y in flags.items():
                    err = errors[method][m] if method in errors else None
                    summary.append(dict(pattern=pattern, rule=rule, group=sid, method=method,
                                        withheld=int(np.isnan(missing[m]).sum()),
                                        mae_c=np.nanmean(abs(err)) if err is not None else "",
                                        rmse_c=np.sqrt(np.nanmean(err**2)) if err is not None else "",
                                        **compare(y[m], ref[m])))
            for margin in (0, 0.2, 0.6):
                lo, hi = bounds(missing, margin, rule=rule)
                pending = lo != hi
                for sid, m in groups(ids):
                    reviews.append(dict(pattern=pattern, rule=rule, margin=margin, group=sid, cases=m.sum(),
                                        reviews=pending[m].sum(), auto_clear=(~hi[m]).sum(),
                                        auto_deduct=lo[m].sum(), auto_extra=(lo[m] & ~ref[m]).sum(),
                                        auto_missed=(~hi[m] & ref[m]).sum(),
                                        flagged_in_review=(ref[m] & pending[m]).sum()))
                if pattern == "hour" and margin == 0 and rule == "any":
                    for i, sid in enumerate(ids):
                        details.append(dict(shipment=sid, start_min=offsets[i % len(x)],
                                            hidden=SENSORS[i // len(x)], benchmark=int(ref[i]),
                                            ignore=int(flags["ignore"][i]), median=int(flags["median"][i]),
                                            ridge=int(flags["ridge"][i]), review=int(pending[i])))
    write("model_comparison", summary)
    write("review_tradeoff", reviews)
    write("masked_hours", details)
