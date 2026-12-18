"""Historical baseline on the legacy encoded matrices. Run from processed/."""

import pandas as pd
import numpy as np


def main():
    X_train = pd.read_csv("train_processed.csv")
    X_valid = pd.read_csv("valid_processed.csv")

    train_meta = pd.read_csv("train_metadata.csv")
    valid_meta = pd.read_csv("valid_metadata.csv")

    y_train = train_meta["is_late"]
    y_valid = valid_meta["is_late"]

    print("Training set:", X_train.shape)
    print("Validation set:", X_valid.shape)

    print("\nTraining labels:")
    print(y_train.value_counts())
    print(y_train.value_counts(normalize=True))

    print("\nValidation labels:")
    print(y_valid.value_counts())
    print(y_valid.value_counts(normalize=True))

    assert len(X_train) == len(y_train), "Training features and labels do not match!"
    assert len(X_valid) == len(y_valid), "Validation features and labels do not match!"

    assert list(X_train.columns) == list(X_valid.columns), \
        "Training and validation feature columns do not match!"

    print("\nMissing values in training set:", X_train.isnull().sum().sum())
    print("Missing values in validation set:", X_valid.isnull().sum().sum())

    print("\nTraining delay rate:", y_train.mean())
    print("Validation delay rate:", y_valid.mean())

    from sklearn.dummy import DummyClassifier

    # 建立多数类基线模型
    majority_model = DummyClassifier(strategy="most_frequent")

    # 只使用训练集进行拟合
    majority_model.fit(X_train, y_train)

    # 在训练集和验证集上预测
    majority_train_pred = majority_model.predict(X_train)
    majority_valid_pred = majority_model.predict(X_valid)

    print("Majority Class Baseline")
    print("Training prediction distribution:")
    print(pd.Series(majority_train_pred).value_counts())

    print("\nValidation prediction distribution:")
    print(pd.Series(majority_valid_pred).value_counts())

    # 自动寻找配送距离特征列
    distance_col = "numeric__seller_customer_distance_km"

    if distance_col in X_train.columns:

        # 使用训练集的第80百分位数作为阈值
        distance_threshold = X_train[distance_col].quantile(0.80)

        # 在训练集和验证集上应用相同阈值
        distance_train_pred = (
            X_train[distance_col] >= distance_threshold
        ).astype(int)

        distance_valid_pred = (
            X_valid[distance_col] >= distance_threshold
        ).astype(int)

        print("Distance Rule")
        print("Distance threshold:", distance_threshold)

    else:
        print("Distance feature not found. Please check the feature name.")

    from sklearn.preprocessing import StandardScaler
    from sklearn.pipeline import Pipeline
    from sklearn.linear_model import LogisticRegression

    # 普通逻辑回归
    logistic_model = Pipeline([
        ("scaler", StandardScaler()),
        ("classifier", LogisticRegression(
            max_iter=2000,
            solver="lbfgs",
            random_state=42
        ))
    ])

    # 平衡逻辑回归
    balanced_model = Pipeline([
        ("scaler", StandardScaler()),
        ("classifier", LogisticRegression(
            max_iter=2000,
            solver="lbfgs",
            class_weight="balanced",
            random_state=42
        ))
    ])
    # 普通 Logistic Regression
    logistic_model.fit(X_train, y_train)

    # Balanced Logistic Regression
    balanced_model.fit(X_train, y_train)

    print("Both models have been successfully trained.")

    # 普通逻辑回归预测概率
    logistic_train_prob = logistic_model.predict_proba(X_train)[:, 1]
    logistic_valid_prob = logistic_model.predict_proba(X_valid)[:, 1]

    # 平衡逻辑回归预测概率
    balanced_train_prob = balanced_model.predict_proba(X_train)[:, 1]
    balanced_valid_prob = balanced_model.predict_proba(X_valid)[:, 1]

    print("Prediction probabilities generated.")

    from sklearn.metrics import (
        accuracy_score,
        precision_score,
        recall_score,
        f1_score,
        roc_auc_score,
        average_precision_score,
        confusion_matrix
    )

    def evaluate_model(y_true, y_pred, y_prob, model_name, dataset_name):

        return {
            "Model": model_name,
            "Dataset": dataset_name,
            "Accuracy": accuracy_score(y_true, y_pred),
            "Precision": precision_score(y_true, y_pred, zero_division=0),
            "Recall": recall_score(y_true, y_pred, zero_division=0),
            "F1": f1_score(y_true, y_pred, zero_division=0),
            "ROC_AUC": roc_auc_score(y_true, y_prob),
            "PR_AUC": average_precision_score(y_true, y_prob)
        }

    baseline_results = []

    # Majority Class Baseline
    baseline_results.append(
        evaluate_model(
            y_valid,
            majority_valid_pred,
            majority_valid_pred,
            "Majority Baseline",
            "Validation"
        )
    )

    # Distance Rule
    if distance_col in X_train.columns:

        baseline_results.append(
            evaluate_model(
                y_valid,
                distance_valid_pred,
                distance_valid_pred,
                "Distance Rule",
                "Validation"
            )
        )

    baseline_results_df = pd.DataFrame(baseline_results)

    print(baseline_results_df.round(4))

    # 使用默认阈值0.5
    logistic_valid_pred_05 = (
        logistic_valid_prob >= 0.5
    ).astype(int)

    balanced_valid_pred_05 = (
        balanced_valid_prob >= 0.5
    ).astype(int)

    model_results = []

    model_results.append(
        evaluate_model(
            y_valid,
            logistic_valid_pred_05,
            logistic_valid_prob,
            "Logistic Regression",
            "Validation"
        )
    )

    model_results.append(
        evaluate_model(
            y_valid,
            balanced_valid_pred_05,
            balanced_valid_prob,
            "Balanced Logistic Regression",
            "Validation"
        )
    )

    model_results_df = pd.DataFrame(model_results)

    print(model_results_df.round(4))

    from sklearn.metrics import f1_score

    def find_best_threshold(y_true, y_prob):

        thresholds = np.arange(0.01, 1.00, 0.01)

        threshold_results = []

        for threshold in thresholds:

            predictions = (y_prob >= threshold).astype(int)

            f1 = f1_score(
                y_true,
                predictions,
                zero_division=0
            )

            threshold_results.append({
                "Threshold": threshold,
                "F1": f1
            })

        threshold_df = pd.DataFrame(threshold_results)

        best_row = threshold_df.loc[
            threshold_df["F1"].idxmax()
        ]

        return best_row["Threshold"], threshold_df


    # 普通逻辑回归最佳阈值
    logistic_best_threshold, logistic_threshold_df = (
        find_best_threshold(y_valid, logistic_valid_prob)
    )

    # 平衡逻辑回归最佳阈值
    balanced_best_threshold, balanced_threshold_df = (
        find_best_threshold(y_valid, balanced_valid_prob)
    )

    print("Logistic Regression best threshold:",
          logistic_best_threshold)

    print("Balanced Logistic Regression best threshold:",
          balanced_best_threshold)

    # 使用验证集选出的阈值进行预测
    logistic_valid_pred_best = (
        logistic_valid_prob >= logistic_best_threshold
    ).astype(int)

    balanced_valid_pred_best = (
        balanced_valid_prob >= balanced_best_threshold
    ).astype(int)

    # 评估结果
    optimized_results = []

    optimized_results.append(
        evaluate_model(
            y_valid,
            logistic_valid_pred_best,
            logistic_valid_prob,
            "Logistic Regression (Optimized)",
            "Validation"
        )
    )

    optimized_results.append(
        evaluate_model(
            y_valid,
            balanced_valid_pred_best,
            balanced_valid_prob,
            "Balanced Logistic Regression (Optimized)",
            "Validation"
        )
    )

    optimized_results_df = pd.DataFrame(optimized_results)

    print(optimized_results_df.round(4))

    import matplotlib.pyplot as plt
    from sklearn.metrics import ConfusionMatrixDisplay

    fig, axes = plt.subplots(1, 4, figsize=(16, 4))

    predictions = [
        ("Majority Baseline", majority_valid_pred),
        ("Distance Rule", distance_valid_pred if distance_col in X_train.columns else majority_valid_pred),
        ("Logistic Regression", logistic_valid_pred_best),
        ("Balanced Logistic Regression", balanced_valid_pred_best)
    ]

    for ax, (name, pred) in zip(axes, predictions):

        ConfusionMatrixDisplay.from_predictions(
            y_valid,
            pred,
            display_labels=["Not Late", "Late"],
            cmap="Blues",
            ax=ax,
            colorbar=False
        )

        ax.set_title(name)

    plt.tight_layout()
    plt.show()

    all_results = pd.concat(
        [
            baseline_results_df,
            model_results_df,
            optimized_results_df
        ],
        ignore_index=True
    )

    print(all_results.round(4))

    # 保存验证集模型比较结果
    all_results.to_csv(
        "baseline_model_comparison_validation.csv",
        index=False
    )

    # 提取标准化后的逻辑回归系数
    logistic_coefficients = (
        logistic_model.named_steps["classifier"].coef_[0]
    )

    coefficient_df = pd.DataFrame({
        "Feature": X_train.columns,
        "Coefficient": logistic_coefficients
    })

    coefficient_df["Abs_Coefficient"] = (
        coefficient_df["Coefficient"].abs()
    )

    coefficient_df = coefficient_df.sort_values(
        by="Abs_Coefficient",
        ascending=False
    )

    print(coefficient_df.head(20))

    coefficient_df.to_csv(
        "logistic_regression_coefficients.csv",
        index=False
    )

    balanced_coefficients = (
        balanced_model.named_steps["classifier"].coef_[0]
    )

    balanced_coefficient_df = pd.DataFrame({
        "Feature": X_train.columns,
        "Coefficient": balanced_coefficients
    })

    balanced_coefficient_df["Abs_Coefficient"] = (
        balanced_coefficient_df["Coefficient"].abs()
    )

    balanced_coefficient_df = balanced_coefficient_df.sort_values(
        by="Abs_Coefficient",
        ascending=False
    )

    print(balanced_coefficient_df.head(20))

    balanced_coefficient_df.to_csv(
        "balanced_logistic_regression_coefficients.csv",
        index=False
    )

    top_features = coefficient_df.head(15).sort_values(
        by="Coefficient"
    )

    plt.figure(figsize=(10, 7))

    plt.barh(
        top_features["Feature"],
        top_features["Coefficient"]
    )

    plt.axvline(0, linestyle="--", linewidth=1)

    plt.xlabel("Standardized Logistic Regression Coefficient")
    plt.ylabel("Feature")
    plt.title("Top 15 Features - Logistic Regression")

    plt.tight_layout()
    plt.show()

    import joblib

    joblib.dump(
        logistic_model,
        "baseline_logistic_regression.pkl"
    )

    joblib.dump(
        balanced_model,
        "baseline_balanced_logistic_regression.pkl"
    )

    print("Baseline models saved successfully.")


if __name__ == "__main__":
    main()
