"""Summarize deliveries and inspect the feature matrix used by the V5 models."""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from config.model_config import FEATURES, SPLITS
from scripts.evaluate_v5 import build_features


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", required=True, type=Path)
    parser.add_argument("--split-dir", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    data = pd.read_csv(args.dataset)
    data["purchase_month"] = pd.to_datetime(data.order_purchase_timestamp).dt.to_period("M")
    data["same_state"] = data.customer_state.eq(data.seller_state)
    profiles = {
        "month": data.purchase_month,
        "same_state": data.same_state,
        "distance_quintile": pd.qcut(data.seller_customer_distance_km, 5, duplicates="drop"),
        "freight_quintile": pd.qcut(data.total_freight, 5, duplicates="drop"),
        "item_count": data.item_count,
        "main_category": data.main_category,
    }
    tables = []
    for label, groups in profiles.items():
        stats = data.groupby(groups, observed=True).is_late.agg(orders="size", late="sum", late_rate="mean")
        stats.index = stats.index.astype(str)
        stats.index.name = "group"
        tables.append(stats.reset_index().assign(dimension=label))
    profile = pd.concat(tables, ignore_index=True)
    profile.to_csv(args.out / "late_profiles.csv", index=False)
    data.is_late.value_counts().sort_index().rename("orders").to_csv(args.out / "class_balance.csv")

    feature_audits = []
    for split in SPLITS:
        frame = pd.read_csv(args.split_dir / f"{split}.csv")
        matrix = build_features(frame)
        if matrix.columns.tolist() != FEATURES or len(FEATURES) != 19:
            raise ValueError("Unexpected final feature schema")
        if np.isinf(matrix.select_dtypes(include="number")).any().any():
            raise ValueError(f"{split} contains infinite inputs")
        feature_audits.append(pd.DataFrame({
            "split": split, "feature": FEATURES, "dtype": matrix.dtypes.astype(str).to_numpy(),
            "orders": len(matrix), "missing": matrix.isna().sum().to_numpy(),
            "distinct": matrix.nunique().to_numpy(),
        }))
    pd.concat(feature_audits, ignore_index=True).to_csv(args.out / "feature_audit.csv", index=False)

    monthly = profile.loc[profile.dimension.eq("month") & profile.orders.ge(100)]
    months = pd.to_datetime(monthly.group)
    fig, (volume, rate) = plt.subplots(2, 1, figsize=(9, 5), sharex=True, layout="constrained")
    volume.bar(months, monthly.orders, width=22, color="#477A92")
    volume.set_ylabel("Orders")
    rate.plot(months, monthly.late_rate * 100, marker="o", color="#B35F53")
    rate.set(xlabel="Purchase month", ylabel="Late orders (%)")
    fig.savefig(args.out / "monthly_delivery_profile.png", dpi=180)
    plt.close(fig)
    print(f"{len(data):,} orders, {data.is_late.mean():.2%} late, {len(FEATURES)} model inputs")


if __name__ == "__main__":
    main()

