"""Run the four basic benchmark methods on the final V5 train and validation splits."""
import argparse
from pathlib import Path

import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_limits

from config.model_config import LR, SEED
from scripts.evaluate_v5 import build_features, choose_threshold, evaluate, pipeline


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split-dir", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    train = pd.read_csv(args.split_dir / "train.csv")
    valid = pd.read_csv(args.split_dir / "valid.csv")
    x_train, x_valid = build_features(train), build_features(valid)
    rows = []

    dummy = DummyClassifier(strategy="most_frequent").fit(x_train, train.is_late)
    rows.append({"Model": "Majority Baseline", "Setting": "fixed",
                 **evaluate(valid.is_late, dummy.predict(x_valid), 0.5)})
    distance = "seller_customer_distance_km"
    cutoff = x_train[distance].quantile(0.8)
    distance_flag = x_valid[distance].fillna(x_train[distance].median()).ge(cutoff)
    rows.append({"Model": "Distance Rule", "Setting": "train distance 80th percentile",
                 **evaluate(valid.is_late, distance_flag.astype(int), 0.5)})

    for name, weight in ((LR, None), ("Balanced Logistic Regression", "balanced")):
        model = pipeline(LogisticRegression(
            max_iter=2000, solver="lbfgs", random_state=SEED, class_weight=weight,
        ))
        with threadpool_limits(limits=2):
            model.fit(x_train, train.is_late)
            score = model.predict_proba(x_valid)[:, 1]
        for setting, threshold in (("fixed", 0.5), ("validation F1", choose_threshold(valid.is_late, score))):
            rows.append({"Model": name, "Setting": setting, **evaluate(valid.is_late, score, threshold)})

    args.out.mkdir(parents=True, exist_ok=True)
    table = pd.DataFrame(rows)
    table.to_csv(args.out / "validation_baselines.csv", index=False)
    print(table[["Model", "Setting", "Threshold", "AP", "ROC_AUC", "F1"]].to_string(index=False))


if __name__ == "__main__":
    main()

