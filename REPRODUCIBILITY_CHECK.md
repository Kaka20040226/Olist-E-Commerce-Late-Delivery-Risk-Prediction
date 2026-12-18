# Reproducibility Check

Verified on 8 December 2026 with Windows, Python 3.12.13, CatBoost 1.2.10, LightGBM 4.6.0, XGBoost 3.4.1, scikit-learn 1.9.1, pandas 2.3.3, NumPy 2.3.5, SciPy 1.16.3, Matplotlib 3.10.6 and threadpoolctl 3.5.0.

## Executed checks

| Stage | Verification |
| --- | --- |
| 1. Data Processing | Rebuilt the order table from all seven raw CSVs in the original advanced-modeling archive. The orders table matches the original evaluation orders SHA-256 (`8df58ef3…`). Recomputed every calendar-date label, all three memberships, purchase times and `promise_days` with zero row mismatches. The timestamp definition yields 7,826 late orders, including 1,292 deliveries on the promised calendar date. |
| 2. EDA and Feature Engineering | Generated descriptive profiles and class-balance and feature-audit tables, plus the monthly plot. Verified the 14 numerical and five categorical inputs in all splits. Re-executed the core historical EDA notebook to generate its three 154-column legacy matrices. |
| 3. Basic Modeling | Trained the four benchmark variants under the final V5 split. Also ran the historical script on the regenerated legacy matrices, reproducing the reported validation AP at four decimals for both Logistic Regression variants (0.0695 and 0.0726). |
| 4. Advanced Modeling | Refitted all eight classifiers on final V5 training rows using the delivered hyperparameter choices. The final model selection and all eight validation-selected thresholds matched. |
| 5. Model Evaluation | Regenerated the validation and test predictions, metric tables, PR/reliability and SHAP plots, permutation importance, Top-K and subgroup tables, and both bootstrap CIs using 2,000 replicates per method. Verified the bundled original prediction hashes against their source manifest. |

The raw rebuild produced 96,470 eligible orders and 6,534 late orders. The training, validation, and test cohorts contain 57,184 / 13,519 / 12,507 orders and 3,469 / 728 / 601 late orders. The two embargoes remove 12,831 orders. Maturity screening removes 401 further training orders and 28 validation orders.

The rebuilt table has the same row order, keys, fields and labels as the delivered merge-first table. Seller-to-customer distance differs by at most `9.1e-13` km. This changes the wide-table hash from `fe327af6…` to `afef4751…`, as well as the train and validation CSV hashes. The test split CSV is byte-identical. The evaluator requires the original orders checksum and audits rows, dates and split membership.

All eight validation and test AP, ROC-AUC and Brier values match the source tables to nine decimal places. Every model's validation and test flags match. Across both splits, the largest absolute score difference is `1.86e-14`, and all CatBoost, XGBoost and LightGBM scores match exactly as parsed floats. Prediction CSV byte hashes can differ even when the reported results agree.

| Final test result | Reproduced value |
| --- | ---: |
| CatBoost AP | 0.114899 |
| CatBoost ROC-AUC | 0.726526 |
| Logistic Regression AP | 0.065548 |
| AP difference | 0.049351 |
| 95% paired order-bootstrap CI for AP difference | [0.037840, 0.061741] |
| 95% paired seven-day-block bootstrap CI for AP difference | [0.016579, 0.078042] |
| CatBoost Brier score | 0.047765 |
| Constant validation-prior Brier score | 0.045778 |

The final report quotes CatBoost Brier as 0.0479. Both the supplied final table and the fresh calculation give 0.047765, which rounds to 0.0478. The report's interpretation relative to the constant-prior reference still holds.

## Thresholds and capacity results

| Snapshot | CatBoost threshold | Evidence |
| --- | ---: | --- |
| Final V5 merge-first model-evaluation CSVs | 0.13 | Test counts TN 9,086, FP 2,820, FN 244, TP 357. Validation and test code reproduce the supplied flags. |
| Historical pre-merge advanced results | 0.16 | Test counts TN 10,243, FP 1,663, FN 357, TP 244, reconstructed from the historical test prediction file. |
| Business-analysis back-test in the final report | 0.13 | The paper reports the workload and coverage for a separate score snapshot. The independent business code and score file were absent from the supplied stages. |

The report also attributes 0.16 to its earlier model-evaluation handoff. The supplied latest evaluation code and metadata select 0.13 for the merge-first CatBoost refit. Historical and final diagnostic files retain their own snapshot and threshold. Independently ranking the bundled final CatBoost test scores recovers 264 of 601 late orders in the top 15% and 317 of 601 in the top 20%, matching the report aggregates. The independent business snapshot would be required to verify exact per-order identity and reproduce its full workflow.

## Code and packaging decisions

- Shared the split and model-feature configuration. Standardized the run commands around project-relative paths and added a pipeline entry point that reads the raw Olist archive. The source evaluator required two team archives and an older comparison dataset. The packaged evaluator consumes the regenerated order table and split exports and keeps the original result snapshot for verification.
- Added V5 EDA and benchmark entry points that use the final feature generator and split. Preserved the historical EDA and tuning notebook code with portable inputs and cleared execution outputs. The original baseline remains available as a historical entry point.
- The source environment pinned LightGBM 4.7.0. A small standalone fit and the full run both hit a native access violation with its Windows wheel. The tested Windows pin is 4.6.0 with the same model parameters. The original 4.7.0 pin is retained for other platforms. LightGBM may emit a feature-name warning with the Windows combination. The fitted pipeline uses the same transformed column order, and the reproduced scores agree with the final source scores.
- Removed duplicate data tables, intermediate legacy matrices, unused serialized models and macOS metadata from the submission. Kept original result tables, predictions, figures and relevant historical code. The final pipeline refits models and regenerates processed tables from the public data.

## Verification boundaries

The historical advanced notebook completed all three folds and generated validation and test outputs. Its fresh run selected XGBoost candidate index 1 rather than the archived index 2. Logistic Regression led the historical rerun on validation AP, while the archived historical run selected CatBoost. The historical CatBoost test AP was 0.116938 in this rerun and 0.106861 in the saved table. The exact source of this historical discrepancy remains unresolved. The canonical V5 refit uses the saved candidate settings and reproduced the final result tables.

The main workflow was run on Windows with the platform-specific requirements. The non-Windows dependency combination and optional historical geemap visualization were not run. Some historical reports describe globally imputed package values and descriptive EDA across the test period. The final merge-first table preserves missing package totals for training-fold imputation. The distance reference still uses postal and state coordinates. The retrospective sample and early EDA should be taken into account when interpreting the out-of-time results.

All packaged Python sources were compiled and imported. The notebook code cells were parsed and compiled, and the historic EDA and advanced code cells were executed in order in stand-alone Python. See [Source Inventory](SOURCE_INVENTORY.md) for the file-by-file handling and [README](README.md) for the reproduction commands.

