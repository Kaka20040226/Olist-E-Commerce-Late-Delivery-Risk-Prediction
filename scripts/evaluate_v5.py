"""Refit and evaluate the final Olist V5 models from the audited data exports."""
import argparse
import hashlib
import io
import json
from pathlib import Path
from zipfile import ZipFile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from catboost import CatBoostClassifier, Pool
from lightgbm import LGBMClassifier
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import AdaBoostClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, precision_recall_curve, roc_auc_score
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier
from threadpoolctl import threadpool_limits
from xgboost import XGBClassifier


from config.model_config import (
    CB, LR, SPLITS, EXPECTED_COUNTS, NUMERIC, CATEGORICAL, FEATURES, LOG_COLUMNS,
    EXPECTED_ORDERS_HASH, FORMAL_HASH, SOURCE_CHOICES, REGION, COLORS, SEED,
)
from src.data_processing.raw_tables import archive_member

def require(condition, issue):
    if not condition:
        raise ValueError(issue)


def order_index(table):
    return table.set_index("order_id", verify_integrity=True)


def match(left, right, name):
    a, b = left.align(right, join="outer")
    require(left.index.difference(right.index).empty and right.index.difference(left.index).empty,
            f"{name}: order IDs differ")
    require(a.eq(b).all(), f"{name}: values differ")


def audit_splits(mother, raw_orders, split_dir):
    purchase = "order_purchase_timestamp"
    dates = [purchase, "order_delivered_customer_date", "order_estimated_delivery_date"]
    raw = order_index(pd.read_csv(io.BytesIO(raw_orders), usecols=["order_id", "order_status", *dates],
                                 parse_dates=dates))
    eligible = raw.loc[raw.order_status.eq("delivered") & raw[dates].notna().all(axis=1)]
    actual, estimated = [eligible[c].dt.normalize() for c in dates[1:]]
    label = actual.gt(estimated).astype(int)
    promise = (estimated - eligible[purchase].dt.normalize()).dt.days
    delay = (actual - estimated).dt.days
    match(mother.is_late, label, "modeling table labels")
    match(pd.to_datetime(mother[purchase]), eligible[purchase], "modeling table purchase timestamps")
    require((len(eligible), int(label.sum())) == (96470, 6534), "Unexpected eligible population")
    eligible = eligible.loc[mother.index]

    audits, splits = [], {}
    for split, (start, stop, cutoff) in SPLITS.items():
        selector = pd.Series(True, index=mother.index)
        if start:
            selector &= eligible[purchase].ge(pd.Timestamp(start))
        if stop:
            selector &= eligible[purchase].lt(pd.Timestamp(stop))
        mature = selector.copy()
        if cutoff:
            mature &= eligible[dates[1]].lt(pd.Timestamp(cutoff))
        ids = mother.index[mature]
        exported = order_index(pd.read_csv(split_dir / (split + ".csv")))
        match(exported.is_late, label.loc[ids], split + " labels")
        match(exported.promise_days, promise.loc[ids], split + " promise days")
        pd.testing.assert_frame_equal(exported[mother.columns], mother.loc[exported.index], check_dtype=False)
        require(exported.index.equals(ids), f"{split}: exported order differs from training order")
        counts = (int(selector.sum()), len(ids), int(label.loc[ids].sum()))
        require(counts == EXPECTED_COUNTS[split], f"{split}: unexpected sample counts {counts}")
        audits.append({
            "split": split, "purchase_start": start, "purchase_end_exclusive": stop,
            "actual_delivery_cutoff_exclusive": cutoff, "candidates": counts[0], "orders": counts[1],
            "immature_removed": counts[0] - counts[1], "late": counts[2], "late_rate": counts[2] / counts[1],
            "first_purchase": str(eligible.loc[ids, purchase].min()),
            "last_purchase": str(eligible.loc[ids, purchase].max()),
        })
        splits[split] = mother.loc[ids].assign(promise_days=promise, delay_days=delay)
    require(sum(len(x) for x in splits.values()) == len(set().union(*(x.index for x in splits.values()))),
            "Train, validation and test orders overlap")
    return audits, splits, {
        "eligible": len(eligible), "late": int(label.sum()),
        "same_day_timestamp_late": int((eligible[dates[1]].gt(eligible[dates[2]]) & label.eq(0)).sum()),
        "gap_orders": len(eligible) - sum(a["candidates"] for a in audits),
    }


def build_features(table):
    ts = pd.to_datetime(table.order_purchase_timestamp)
    derived = table.assign(
        purchase_year=ts.dt.year, purchase_hour=ts.dt.hour,
        purchase_month=ts.dt.month.astype(str), purchase_weekday=ts.dt.dayofweek.astype(str),
        is_weekend=ts.dt.dayofweek.ge(5).astype(int),
        same_state=table.customer_state.eq(table.seller_state).astype(int),
        cust_region=table.customer_state.map(REGION).fillna("OTH"),
        sell_region=table.seller_state.map(REGION).fillna("OTH"),
    )
    x = derived[FEATURES].copy()
    x[LOG_COLUMNS] = np.log1p(x[LOG_COLUMNS])
    return x


def pipeline(estimator):
    transformer = ColumnTransformer([
        ("numeric", SimpleImputer(strategy="median", add_indicator=True), NUMERIC),
        ("category", make_pipeline(
            SimpleImputer(strategy="constant", fill_value="missing"),
            OneHotEncoder(handle_unknown="ignore", sparse_output=False),
        ), CATEGORICAL),
    ])
    return Pipeline([
        ("preprocess", transformer), ("scale", StandardScaler()), ("model", estimator),
    ])


def candidates():
    # Winning configurations from the V5 manifest and notebook. No test-based selection.
    return {
        LR: pipeline(LogisticRegression(max_iter=2000, solver="lbfgs", class_weight="balanced", random_state=SEED)),
        "DecisionTree": pipeline(DecisionTreeClassifier(
            max_depth=10, min_samples_leaf=50, class_weight="balanced", random_state=SEED)),
        "RandomForest": pipeline(RandomForestClassifier(
            n_estimators=200, max_depth=12, min_samples_leaf=20, class_weight="balanced_subsample",
            max_features="sqrt", random_state=SEED, n_jobs=2)),
        "XGBoost": pipeline(XGBClassifier(
            n_estimators=250, max_depth=3, learning_rate=.05, min_child_weight=5,
            subsample=.8, colsample_bytree=.8, reg_lambda=5, scale_pos_weight=5, tree_method="hist",
            objective="binary:logistic", eval_metric="logloss", random_state=SEED, n_jobs=2)),
        "LightGBM": pipeline(LGBMClassifier(
            n_estimators=300, max_depth=7, learning_rate=.05, num_leaves=15, min_child_samples=30,
            reg_lambda=5, scale_pos_weight=1, verbose=-1, random_state=SEED, n_jobs=2)),
        CB: CatBoostClassifier(iterations=400, depth=4, learning_rate=.05, l2_leaf_reg=5,
                              verbose=False, random_seed=SEED, thread_count=2, allow_writing_files=False),
        "AdaBoost": pipeline(AdaBoostClassifier(n_estimators=100, learning_rate=.05, random_state=SEED)),
        "MLP Neural Network": pipeline(MLPClassifier(
            hidden_layer_sizes=(64, 32), alpha=1., max_iter=200, early_stopping=True, random_state=SEED)),
    }


def cat_input(x):
    return x.assign(**{c: x[c].fillna("missing").astype(str) for c in CATEGORICAL})


def confusion(y, score, threshold):
    pred = np.asarray(score) >= threshold
    y = np.asarray(y, dtype=bool)
    tp = int((y & pred).sum())
    fp = int((~y & pred).sum())
    fn = int((y & ~pred).sum())
    tn = int((~y & ~pred).sum())
    precision = tp / (tp + fp) if tp + fp else 0.
    recall = tp / (tp + fn) if tp + fn else np.nan
    return {
        "TN": tn, "FP": fp, "FN": fn, "TP": tp, "Precision": precision, "Recall": recall,
        "F1": 2 * tp / (2 * tp + fp + fn) if tp + fp + fn else 0.,
        "Accuracy": (tp + tn) / len(y), "Alert_rate": (tp + fp) / len(y),
        "FPR": fp / (fp + tn) if fp + tn else np.nan,
    }


def evaluate(y, score, threshold):
    y, score = np.asarray(y), np.asarray(score)
    require(len(y) and np.isfinite(score).all() and np.all((score >= 0) & (score <= 1)), "Invalid scores")
    result = {"orders": len(y), "late": int(y.sum()), "late_rate": y.mean(), "Threshold": threshold,
              "AP": average_precision_score(y, score) if np.any(y) else np.nan,
              "ROC_AUC": roc_auc_score(y, score) if len(np.unique(y)) == 2 else np.nan,
              "Brier": np.mean((y - score) ** 2), "mean_score": score.mean(),
              **confusion(y, score, threshold)}
    order = np.argsort(-score, kind="stable")
    for pct in (5, 10):
        k = int(np.ceil(len(y) * pct / 100))
        hits = int(y[order[:k]].sum())
        result.update({
            f"Orders_top{pct}": k, f"Hits_top{pct}": hits, f"Precision_top{pct}": hits / k,
            f"Recall_top{pct}": hits / y.sum() if y.sum() else np.nan,
            f"Lift_top{pct}": hits / k / y.mean() if y.mean() else np.nan,
        })
    return result


def rank_metrics(y, first, second, rounds, timestamps):
    rng = np.random.default_rng(SEED)
    n = len(y)
    day = pd.to_datetime(timestamps).dt.normalize()
    first_day = day.min()
    day_indices = (day - first_day).dt.days.to_numpy()
    days = int(day_indices.max()) + 1
    ids_by_day = [np.flatnonzero(day_indices == d) for d in range(days)]
    draws = []
    for method in ("paired_order", "paired_7day_blocks"):
        for _ in range(rounds):
            if method == "paired_order":
                idx = rng.integers(0, n, size=n)
            else:
                starts = rng.integers(0, days, size=int(np.ceil(days / 7)))
                sampled = ((starts[:, None] + np.arange(7)) % days).ravel()[:days]
                idx = np.concatenate([ids_by_day[d] for d in sampled])
            yy = y[idx]
            if len(np.unique(yy)) < 2:
                continue
            a, b = first[idx], second[idx]
            ap_a, ap_b = average_precision_score(yy, a), average_precision_score(yy, b)
            roc_a, roc_b = roc_auc_score(yy, a), roc_auc_score(yy, b)
            draws.append((method, ap_a, ap_b, ap_a - ap_b, roc_a, roc_b, roc_a - roc_b))
    columns = ["method", "CatBoost AP", "LR AP", "AP difference", "CatBoost ROC-AUC", "LR ROC-AUC", "ROC-AUC difference"]
    df = pd.DataFrame(draws, columns=columns)
    rows = []
    for method, values in df.groupby("method"):
        for metric in columns[1:]:
            lo, hi = values[metric].quantile([.025, .975]).to_numpy()
            rows.append({"method": method, "metric": metric, "replicates": len(values), "lo": lo, "hi": hi})
    return pd.DataFrame(rows)


def grouped(frame, groups, thresholds, group_name):
    rows = []
    for group, part in frame.groupby(groups, observed=True, sort=True):
        for name in (CB, LR):
            rows.append({"dimension": group_name, "group": str(group), "Model": name,
                         **evaluate(part.is_late, part[name], thresholds[name])})
    return rows


def errors(frame, thresholds):
    frame = frame.copy()
    frame["month"] = pd.to_datetime(frame.order_purchase_timestamp).dt.to_period("M")
    frame["region"] = frame.customer_state.map(REGION).fillna("OTH")
    frame["promise"] = pd.cut(frame.promise_days, [-np.inf, 14, 21, 28, np.inf],
                              labels=["<=14", "15-21", "22-28", ">=29"])
    frame["distance"] = pd.cut(frame.seller_customer_distance_km, [-np.inf, 100, 500, 1000, np.inf],
                                right=False, labels=["<100", "100-<500", "500-<1000", ">=1000"])
    frame["route"] = np.where(frame.customer_state.eq(frame.seller_state), "same_state", "cross_state")
    rows = []
    for col in ("month", "region", "promise", "distance", "route"):
        rows += grouped(frame, frame[col], thresholds, col)
    late = frame.loc[frame.is_late.eq(1)].copy()
    late["delay_group"] = pd.cut(late.delay_days, [0, 3, 7, 14, np.inf],
                                 labels=["1-3", "4-7", "8-14", ">=15"])
    severity = []
    for label, sub in late.groupby("delay_group", observed=True):
        for name in (CB, LR):
            caught = int(sub[name].ge(thresholds[name]).sum())
            severity.append({"delay_days": str(label), "Model": name, "late": len(sub),
                             "TP": caught, "FN": len(sub) - caught, "Recall": caught / len(sub)})
    return pd.DataFrame(rows), pd.DataFrame(severity)


def reliability(y, score):
    bins = pd.qcut(score, 10, duplicates="drop")
    df = pd.DataFrame({"y": np.asarray(y), "score": np.asarray(score), "bin": bins})
    return df.groupby("bin", observed=True).agg(
        orders=("y", "size"), observed_rate=("y", "mean"), mean_score=("score", "mean")
    ).reset_index(drop=True)


def save_curves(valid, test, out):
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.15), layout="constrained")
    rows = []
    for name in (CB, LR):
        precision, recall, _ = precision_recall_curve(test.is_late, test[name])
        ap = average_precision_score(test.is_late, test[name])
        axs[0].step(recall, precision, where="post", label=f"{name} · AP {ap:.4f}", color=COLORS[name])
        for split, data in [("valid", valid), ("test", test)]:
            stats = reliability(data.is_late, data[name]).assign(split=split, Model=name)
            rows.append(stats)
            if split == "test":
                axs[1].plot(stats.mean_score, stats.observed_rate, "o-", color=COLORS[name], label=name, ms=4)
    rate = test.is_late.mean()
    axs[0].axhline(rate, color="#66727B", ls="--", label=f"Prevalence · {rate:.2%}")
    axs[0].set(xlabel="Recall", ylabel="Precision", title="Test precision–recall", xlim=(0, 1), ylim=(0, 1.03))
    axs[1].plot([0, 1], [0, 1], ls="--", color="#66727B", label="Perfect calibration")
    axs[1].set(xlabel="Mean score per decile", ylabel="Observed late rate", title="Test reliability by score decile",
               xlim=(0, .91), ylim=(0, .91))
    for ax, position in zip(axs, ("upper right", "upper left")):
        ax.grid(alpha=.2)
        ax.legend(loc=position, fontsize=8, frameon=False)
    fig.savefig(out / "01_test_pr_calibration.png", dpi=235)
    plt.close(fig)
    return pd.concat(rows, ignore_index=True)


def explain_model(model, x_valid, valid_score, out):
    x = cat_input(x_valid)
    model_score = model.predict_proba(x)[:, 1]
    np.testing.assert_allclose(model_score, valid_score, rtol=1e-9, atol=5e-12)
    shap = model.get_feature_importance(Pool(x, cat_features=CATEGORICAL), type="ShapValues",
                                        thread_count=2)
    np.testing.assert_allclose(shap.sum(axis=1), model.predict(x, prediction_type="RawFormulaVal"),
                               rtol=1e-9, atol=5e-10)
    values = pd.DataFrame(shap[:, :-1], index=x.index, columns=x.columns)
    importance = values.abs().mean().sort_values(ascending=False).rename("mean_abs_shap").rename_axis("feature")
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.35), layout="constrained")
    top = importance.head(8).sort_values()
    axs[0].barh(top.index, top.values, color="#146D70")
    axs[0].set(xlabel="Mean absolute SHAP (log-odds)", title="Global feature contribution")
    axs[0].grid(axis="x", alpha=.2)
    axs[1].scatter(x.promise_days, values.promise_days, color="#146D70", s=8, alpha=.12, edgecolors="none")
    by_days = values.promise_days.groupby(x.promise_days).agg(["median", "size"])
    by_days = by_days.loc[by_days["size"] >= 25]
    axs[1].plot(by_days.index, by_days["median"], color="#AB592A", linewidth=2, label="Median (n ≥ 25 per day)")
    axs[1].axhline(0, color="#66727B", ls="--")
    axs[1].set(xlabel="Promised delivery window (days)", ylabel="SHAP contribution (log-odds)",
               title="Promised window contribution")
    axs[1].grid(alpha=.2)
    axs[1].legend(frameon=False, fontsize=8)
    fig.savefig(out / "02_validation_shap.png", dpi=235)
    plt.close(fig)
    return importance.reset_index(), by_days.reset_index()


def choose_threshold(y, score):
    grid = np.arange(1, 100) / 100
    f1 = [confusion(y, score, threshold)["F1"] for threshold in grid]
    return float(grid[np.argmax(f1)])


def fit_final(splits):
    matrices = {part: build_features(table) for part, table in splits.items()}
    predictions = {
        part: splits[part][["is_late"]].copy() for part in ("valid", "test")
    }
    models = candidates()
    for name, model in models.items():
        print(f"Training v5-merge-first: {name}", flush=True)
        if name == CB:
            x = {part: cat_input(matrix) for part, matrix in matrices.items()}
            model.fit(x["train"], splits["train"].is_late, cat_features=CATEGORICAL)
        else:
            x = matrices
            model.fit(x["train"], splits["train"].is_late)
        predictions["valid"][name + "_score"] = model.predict_proba(x["valid"])[:, 1].astype(np.float64)
    valid = predictions["valid"]
    thresholds = {
        name: choose_threshold(valid.is_late, valid[name + "_score"]) for name in models
    }
    selected = max(models, key=lambda name: average_precision_score(valid.is_late, valid[name + "_score"]))
    require(selected == CB, f"Validation AP selected {selected}; review the report's SHAP method")
    for name, model in models.items():
        x = cat_input(matrices["test"]) if name == CB else matrices["test"]
        predictions["test"][name + "_score"] = model.predict_proba(x)[:, 1].astype(np.float64)
    for frame in predictions.values():
        for name, threshold in thresholds.items():
            frame[name + "_prediction"] = frame[name + "_score"].ge(threshold).astype(int)
    return models, matrices, predictions, thresholds, selected


def evaluate_exports(splits, predictions, thresholds, out, models, matrices, rounds):
    per_split = {}
    merged = {}
    for part, pred in predictions.items():
        match(pred.is_late, splits[part].is_late, part + " final predictions")
        pred_scores = pred[[name + "_score" for name in thresholds]].rename(
            columns={name + "_score": name for name in thresholds}
        )
        merged[part] = splits[part].join(pred_scores, validate="one_to_one")
        evaluations = []
        for name, threshold in thresholds.items():
            score = pred[name + "_score"]
            require(score.ge(threshold).eq(pred[name + "_prediction"]).all(), f"{part} {name}: flag mismatch")
            evaluations.append({"Model": name, **evaluate(pred.is_late, score, threshold)})
        per_split[part] = pd.DataFrame(evaluations).sort_values("AP", ascending=False, kind="stable")
    valid, test = merged["valid"], merged["test"]
    months = pd.to_datetime(valid.order_purchase_timestamp).dt.strftime("%Y-%m")
    cohorts, severity = errors(test, thresholds)
    workpoint = int(round(100 * thresholds[CB]))
    sensitivity = pd.DataFrame([
        {"split": part, "Model": CB, "Threshold": cutoff / 100,
         "is_selected_threshold": cutoff == workpoint,
         **confusion(frame.is_late, frame[CB], cutoff / 100)}
        for cutoff in range(max(1, workpoint - 4), min(99, workpoint + 4) + 1, 2)
        for part, frame in merged.items()
    ])
    reliability_bins = save_curves(valid, test, out)
    x_valid = cat_input(matrices["valid"])
    with threadpool_limits(limits=2):
        shap, promise_shap = explain_model(models[CB], x_valid, valid[CB], out)
        perm = permutation_importance(models[CB], x_valid, valid.is_late, scoring="average_precision",
                                      n_repeats=3, random_state=SEED, n_jobs=1)
    permutation = pd.DataFrame({
        "Feature": FEATURES, "AP_drop_mean": perm.importances_mean, "AP_drop_std": perm.importances_std,
    }).sort_values("AP_drop_mean", ascending=False)
    print("SHAP checked against this run’s validation scores. Running paired bootstrap.", flush=True)
    bootstrap = rank_metrics(test.is_late.to_numpy(), test[CB].to_numpy(), test[LR].to_numpy(),
                             rounds, test.order_purchase_timestamp)
    return {
        "validation_candidates": per_split["valid"], "test_candidates": per_split["test"],
        "validation_monthly": pd.DataFrame(grouped(valid, months, thresholds, "month")),
        "test_slices": cohorts, "test_late_severity": severity,
        "catboost_threshold_sensitivity": sensitivity, "calibration_deciles": reliability_bins,
        "paired_bootstrap_test": bootstrap, "validation_shap_importance": shap,
        "validation_shap_promise_median": promise_shap, "validation_permutation_importance": permutation,
    }


def main():
    from importlib.metadata import version

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--split-dir", type=Path, required=True)
    parser.add_argument("--raw-zip", type=Path, required=True)
    parser.add_argument("--audit-only", action="store_true")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--bootstrap", type=int, default=2000)
    args = parser.parse_args()
    if args.bootstrap < 1:
        parser.error("--bootstrap must be positive")
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    with ZipFile(args.raw_zip) as archive:
        raw_csv = archive.read(archive_member(archive, "olist_orders_dataset.csv"))
    orders_hash = hashlib.sha256(raw_csv).hexdigest()
    require(orders_hash == EXPECTED_ORDERS_HASH, "Raw Olist orders table differs from the report input")
    mother_hash = hashlib.sha256(args.dataset.read_bytes()).hexdigest()
    mother = order_index(pd.read_csv(args.dataset))
    audits, current, summary = audit_splits(mother, raw_csv, args.split_dir)
    split_hashes = {
        part: hashlib.sha256((args.split_dir / (part + ".csv")).read_bytes()).hexdigest()
        for part in SPLITS
    }
    print("Verified split membership, row order, calendar labels and promise days.", flush=True)
    if args.audit_only:
        pd.DataFrame(audits).to_csv(out / "split_audit.csv", index=False)
        return
    with threadpool_limits(limits=2):
        models, matrices, predictions, thresholds, selected = fit_final(current)
    final_predictions = {}
    for part, filename in [("valid", "validation_predictions.csv"), ("test", "test_predictions.csv")]:
        target = out / filename
        predictions[part].to_csv(target, encoding="utf-8-sig")
        final_predictions[part] = order_index(pd.read_csv(target, float_precision="round_trip"))
        pd.testing.assert_frame_equal(final_predictions[part], predictions[part], check_exact=True)
    diagnostics = evaluate_exports(current, final_predictions, thresholds, out, models, matrices, args.bootstrap)
    diagnostics["split_audit"] = pd.DataFrame(audits)
    for name, frame in diagnostics.items():
        frame.assign(data_version="v5-merge-first").to_csv(out / (name + ".csv"), index=False, encoding="utf-8-sig")
    valid, test = (final_predictions[part] for part in ("valid", "test"))
    meta = {
        **summary, "data_version": "v5-merge-first", "modeling_dataset_sha256": mother_hash,
        "matches_source_csv_hash": mother_hash == FORMAL_HASH,
        "olist_orders_dataset_sha256": orders_hash,
        "split_input_sha256": split_hashes,
        "source_cv_choices": SOURCE_CHOICES, "selected_model": selected, "thresholds": thresholds,
        "threshold_selection": "validation F1, grid 0.01 to 0.99, smallest threshold on ties",
        "bootstrap_seed": SEED, "bootstrap_replicates_requested": args.bootstrap,
        "validation_prior": valid.is_late.mean(),
        "test_brier_validation_prior": float(np.mean((test.is_late - valid.is_late.mean()) ** 2)),
        "software": {name: version(name) for name in ("catboost", "lightgbm", "xgboost", "scikit-learn", "pandas", "numpy")},
        "prediction_sha256": {
            name: hashlib.sha256((out / name).read_bytes()).hexdigest()
            for name in ("validation_predictions.csv", "test_predictions.csv")
        },
    }
    (out / "audit_metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"Wrote eight-model predictions and diagnostics to {out}", flush=True)


if __name__ == "__main__":
    main()


