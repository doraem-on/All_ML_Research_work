"""Cost-aware outage decisions. All predictions are out of shipment."""
import csv
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from study import decision, groups, write, OUT, SENSORS

COSTS = [(1, 1), (5, 1), (1, 5), (1, 9), (1, 20)]


def features(blocks, hidden):
    """Inputs for one absent location. No summaries of the target are used."""
    peers = np.delete(blocks, hidden, axis=-1)
    high = peers.max(-1)
    return np.column_stack([
        high.mean(1), high.max(1), high.min(1), (high > 4).sum(1),
        np.median(peers, axis=(1, 2)), peers.std(axis=(1, 2)),
        peers.mean(axis=(1, 2)), (high[:, -1] - high[:, 0]),
        np.tile(np.eye(len(SENSORS))[hidden], (len(blocks), 1))
    ])


def prior_value(blocks, series, offsets, lag):
    """Return the same position in the previous contiguous hour. Never cross gaps."""
    present = np.r_[False, (series[1:] == series[:-1]) & (np.diff(offsets) == 60)]
    past = np.full((len(series), blocks.shape[2]), np.nan)
    past[np.flatnonzero(present)] = blocks[np.flatnonzero(present)-1, 6-lag//10, :]
    return past.T.flatten()


def fit_scores(blocks, series, past=None):
    """Benchmark an outage with the full grid. Model only logically unresolved rows."""
    mat = np.vstack([features(blocks, j) for j in range(9)])
    sid = np.tile(series, 9)
    target = np.tile(decision(blocks), 9)
    proved = mat[:, 3] >= 3
    use = ~proved
    if past is not None:
        use &= np.isfinite(past)
        mat = np.column_stack([mat, past, (past > 4).astype(float)])
    prob = proved.astype(float)
    for held in np.unique(sid):
        train = (sid != held) & use
        test = (sid == held) & use
        if not test.any():
            continue
        assert set(sid[train]).isdisjoint(sid[test]) and np.unique(target[train]).size == 2
        model = make_pipeline(StandardScaler(), LogisticRegression(alpha=1., solver="lbfgs", max_iter=1000, tol=1e-9))
        model.fit(mat[train], target[train])
        prob[test] = model.predict_proba(mat[test])[:, 1]
    return target, sid, proved, prob


def triage(score, extra_cost, miss_cost, fee=None):
    """A tie between auto actions goes to the grower. Review strict cost exceedances."""
    deduct_loss = extra_cost * (1 - score)
    clear_loss = miss_cost * score
    risk = np.minimum(deduct_loss, clear_loss)
    review = risk > fee if fee is not None else np.zeros_like(score, dtype=bool)
    return deduct_loss < clear_loss, review


def metrics(target, flag, review, extra_cost, miss_cost, fee):
    auto = ~review
    extra = (auto & flag & ~target).sum()
    miss = (auto & ~flag & target).sum()
    cost = extra_cost * extra + miss_cost * miss
    n = len(target)
    return dict(n=n, benchmark_flags=target.sum(), extra=extra, missed=miss, auto_n=auto.sum(),
                referrals=review.sum(), reference_flags_referred=(target & review).sum(),
                mismatches_if_forced=(flag != target).sum(),
                auto_error_rate=(extra + miss) / auto.sum() if auto.any() else "",
                loss_auto=cost, total_if_perfect_review=cost + (fee or 0) * review.sum(),
                total_if_5pct_symmetric_review_error=cost + (fee or 0) * review.sum() +
                .05 * (extra_cost * (review & ~target).sum() + miss_cost * (review & target).sum()))


def evaluate(blocks, series, offsets):
    target, sid, proved, prob = fit_scores(blocks, series)
    with (OUT / "masked_hours.csv").open() as f:
        old = list(csv.DictReader(f))
    n = len(blocks)
    assert len(old) == n * 9
    for i, row in enumerate(old):
        assert (row["shipment"], int(row["start_min"]), row["hidden"], int(row["benchmark"]),
                int(row["median"])) == (sid[i], offsets[i % n], SENSORS[i // n], target[i], proved[i])
    ridge = np.array([bool(int(r["ridge"])) for r in old])
    results, calibration = [], []
    methods = {"peer_logistic": prob}
    for lag in (60, 10):
        past = prior_value(blocks, series, offsets, lag)
        methods[f"persistence_{lag}"] = np.logical_or(proved, past > 4).astype(float)
        methods[f"history_logistic_{lag}"] = fit_scores(blocks, series, past)[3]
    lag60 = prior_value(blocks, series, offsets, 60)
    # A transparent comparator refers every flag supported only by history.
    manual = ~proved & ((lag60 > 4) | ~np.isfinite(lag60))
    for group, m in groups(sid):
        unknown = m & ~proved
        # Compare mean squared probability error against a constant from the training fold.
        prior = np.array([target[(sid != held) & ~proved].mean() for held in np.unique(sid)])
        pred0 = prior[np.searchsorted(np.unique(sid), sid)]
        calibration.append(dict(group=group, unresolved=unknown.sum(), observed_share=target[unknown].mean(),
                                average_score=prob[unknown].mean(),
                                brier_model=((prob[unknown]-target[unknown])**2).mean(),
                                brier_history60_including_fallback=((methods["history_logistic_60"][unknown]-target[unknown])**2).mean(),
                                brier_prior=((pred0[unknown]-target[unknown])**2).mean()))
        for ce, cm in COSTS:
            for method, flag in [("median", proved), ("ridge", ridge)]:
                results.append(dict(group=group, method=method, extra_cost=ce, miss_cost=cm, review_fee="off",
                                    **metrics(target[m], flag[m], np.zeros(m.sum(), bool), ce, cm, None)))
            for fee in (0., .01, .05, .10, .25):
                results.append(dict(group=group, method="review_warm_history_60", extra_cost=ce,
                                    miss_cost=cm, review_fee=fee,
                                    **metrics(target[m], methods["persistence_60"][m].astype(bool), manual[m], ce, cm, fee)))
            for method, scores in methods.items():
                for fee in ((None,) if method.startswith("persistence") else (None, 0., .01, .05, .10, .25)):
                    flag, review = triage(scores[m], ce, cm, fee)
                    # Unavailable history falls back to the median when forced, otherwise refer.
                    if fee is not None and "history" in method:
                        lag = int(method.split("_")[-1])
                        review |= ~proved[m] & np.isnan(prior_value(blocks, series, offsets, lag)[m])
                    results.append(dict(group=group, method=method, extra_cost=ce, miss_cost=cm,
                                        review_fee="off" if fee is None else fee,
                                        **metrics(target[m], flag, review, ce, cm, fee)))
    write("cost_policies", results)
    write("calibration", calibration)
    has_previous = np.isfinite(lag60)
    write("outage_scores", (dict(shipment=row["shipment"], start_min=row["start_min"], hidden=row["hidden"],
                                  reference=row["benchmark"], decisive_peers=int(proved[i]),
                                  peer_score=prob[i], lag60_c=lag60[i] if has_previous[i] else "",
                                  refer_warm_history_60=int(manual[i]),
                                  history60_score=methods["history_logistic_60"][i],
                                  history60_available=int(has_previous[i]), history10_score=methods["history_logistic_10"][i],
                                  review_history60_equal_fee_010=int(not proved[i] and (not has_previous[i] or
                                      .1 < methods["history_logistic_60"][i] < .9)))
                              for i, row in enumerate(old)))
