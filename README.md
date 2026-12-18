# Delivery Delay Prediction for E-commerce Orders

This IBA6102 project uses the Brazilian E-Commerce Public Dataset by Olist to rank orders by late-delivery risk at order placement. Logistics and customer-service teams can use the ranking to prioritize a review queue with limited capacity. The analysis covers orders that were eventually delivered and have both delivery dates. It evaluates historical ranking and capture rates.

## Reproduce the study

Use Python 3.12. Download the public Kaggle archive and place it at `data/raw/olist.zip`, or supply its location with `--raw-zip`. The pipeline reads the CSVs inside the ZIP. [Olist dataset on Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) · [Data files and layout](data/README.md)

```shell
python -m pip install -r requirements.txt
python scripts/run_pipeline.py
```

The pipeline writes to `outputs/reproduced/`. Use `--out` to set a different destination and `--bootstrap` to change the number of replicates per bootstrap method. The report run uses 2,000 per method.

| Stage | Entry point | Generated files |
| --- | --- | --- |
| 1. Data Processing | `src/data_processing/01_build_modeling_dataset.py` and `02_split_dataset_by_time.py` | Order table, train/validation/test tables, split and label audit |
| 2. EDA and Feature Engineering | `scripts/describe_v5.py` and shared `build_features` in `scripts/evaluate_v5.py` | Class balance, late-delivery profiles, a monthly plot, and a 19-column feature audit |
| 3. Basic Modeling | `scripts/baseline_v5.py` | Validation comparison of majority class, train-distance rule, and regular and balanced Logistic Regression |
| 4. Advanced Modeling | `fit_final` in `scripts/evaluate_v5.py` | Eight refitted models in memory and validation-selected thresholds. The historical notebook contains the three-fold hyperparameter search and its candidate grids. |
| 5. Model Evaluation | `evaluate_exports` in `scripts/evaluate_v5.py` | Validation/test predictions and metrics, PR and reliability curves, SHAP and permutation importance, paired bootstrap, and subgroup and capacity tables |

From the project root, each stage module also accepts `--help`, for example `python -m scripts.evaluate_v5 --help`. `config/model_config.py` holds shared split boundaries, feature lists, seed 42, and source configuration indices. The `outputs/model_results/` directory contains the supplied result snapshot. `notebooks/` and `references/` hold the original analytical workflows and supporting historical results. [Historical workflow instructions](references/README.md)

## Label and temporal split

The final cohort contains 96,470 delivered orders with complete actual and estimated delivery dates. The calendar-date label is positive when the actual date follows the promised date. There are 6,534 late orders (6.77%). Delivery later on the same promised date counts as on time.

| Split | Purchase time | Actual delivery cutoff | Orders | Late |
| --- | --- | --- | ---: | ---: |
| Train | Before 2018-03-02 | Before 2018-04-01 | 57,184 | 3,469 |
| Validation | 2018-04-01 through 2018-05-31 | Before 2018-07-01 | 13,519 | 728 |
| Test | From 2018-07-01 | All eligible orders in the test window | 12,507 | 601 |

The March 2–31 and June embargoes exclude 12,831 orders. The maturity cutoffs remove another 401 training candidates and 28 validation candidates. The historical hyperparameter search uses three expanding training windows, 60-day validation windows, a 30-day embargo and actual-delivery cutoffs. The final merge-first refit reuses the selected configurations. Validation AP selects the leading model and validation F1 selects thresholds on a 0.01–0.99 grid. Earlier exploratory analysis inspected test-period patterns.

## Order-time features and preprocessing

| Group | Predictors |
| --- | --- |
| Counts | `item_count`, `distinct_product_count`, `distinct_seller_count`, `category_count` |
| Value, size and distance | `total_price`, `total_freight`, `total_weight_g`, `total_volume_cm3`, `seller_customer_distance_km` |
| Time and route | `purchase_year`, `purchase_hour`, `is_weekend`, `same_state`, `promise_days` |
| Categorical | `main_category`, `purchase_month`, `purchase_weekday`, `cust_region`, `sell_region` |

`promise_days` is the estimated delivery calendar date minus the purchase calendar date. The dataset documents the estimated date as communicated at purchase. The feature matrix excludes raw delivery timestamps, realized duration, review scores, final order status and payment aggregates. Actual delivery information supports label construction, maturity checks and retrospective error analysis.

The five value, size and distance inputs use `log1p`. Customer and seller states map to five IBGE regions, with an `OTH` fallback. Non-CatBoost models use training-fitted median imputation with missingness indicators, a categorical missing value, one-hot encoding with unseen categories ignored, and standardization. CatBoost handles the categorical inputs natively.

## Classifiers and imbalance

| Model | Final class weighting |
| --- | --- |
| Logistic Regression | `class_weight='balanced'` |
| Decision Tree | `class_weight='balanced'` |
| Random Forest | `class_weight='balanced_subsample'` |
| XGBoost | `scale_pos_weight=5` |
| LightGBM | `scale_pos_weight=1` (neutral) |
| CatBoost, AdaBoost, MLP | Estimator default |

The pipeline does not resample classes. CatBoost uses 400 iterations, depth 4, learning rate 0.05, L2 leaf regularization 5 and seed 42. See `candidates()` for the full model settings.

## Evaluation and saved results

Average Precision (AP) and ROC-AUC measure ranking. The evaluator also computes precision, recall, F1, confusion counts, Brier score, reliability by score decile, and top-5% and top-10% precision, recall and lift. It compares CatBoost with Logistic Regression using paired order and seven-day-block bootstrap. CatBoost SHAP is computed on the validation set with the same model that generates its scores.

In the supplied merge-first snapshot, CatBoost has test AP **0.1149** and ROC-AUC **0.7265**. The Logistic Regression test AP is **0.0655**. The final merge-first CatBoost CSV uses **0.13**. The report attributes **0.16** to an earlier evaluation handoff. The supplied pre-merge advanced results also record **0.16**, with their own predictions and confusion counts. The final report also attributes **0.13** to a separate business-analysis back-test. Its original score export was not supplied. Keep threshold-specific figures tied to their named snapshot. [Reproducibility checks and report discrepancies](REPRODUCIBILITY_CHECK.md)

The submitted metrics and predictions are preserved under `outputs/model_results/`. The reproduction record gives the observed differences for a fresh Windows run and describes the platform-specific LightGBM pin.

