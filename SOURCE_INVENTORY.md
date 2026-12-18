# Source Inventory

This inventory covers the five provided directories, the final report and the two source ZIPs used in the evaluation handoff. Stage documents describe earlier project decisions and dependencies. The current submission scope follows the project request. SHA-256 prefixes identify the original files.

## Data and experiment versions

- Final V5 merge-first table SHA-256 is `fe327af6cca5fb5be4ad3d02714b100e523ce6d007d1d1337539b0397d3f70fa`. The final evaluation predictions, thresholds and diagnostics use this table.
- Historical table SHA-256 is `096b24eb2ba3d1100b2b3d3a9643ad5c419904503336cdc181f6690488bd1560`. Stages 2 and 3 used the quantile split and 18 inputs. Stage 4 ran maturity-aware CV with 19 inputs on this older wide table.
- The EDA and baseline data, encoded feature files and processed matrices are byte-identical duplicates across their directories. The modeling-table versions agree on keys, labels and purchase times. Revised category, package dimensions and seller geography change a small number of feature values.
- The Stage 4 original ZIP contains eight raw CSVs absent from its extracted folder. Seven are consumed by the pipeline. Its raw orders hash matches the final evaluation input. The packaged evaluator uses the raw archive and regenerated table/splits directly. The historical source evaluator used the old table, manifest, score tables and Stage 1 exports in the two team archives.
- The historical EDA notebook provided here checks calendar-date labels despite the final report describing earlier timestamp-label EDA. Its split and feature exports are still historical. The stage handoff leakage note lists 7.14%, 6.62% and 7.48% for V5 windows. Row-level recomputation gives 6.0664%, 5.3850% and 4.8053%.

## Stage 1 Data Processing

Source folder `ml_data_jinyi/ml_data_jinyi`. 8 files.

| Source file | Type | Contents | Code | Version | Purpose and dependencies | Disposition | SHA-256 prefix |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `Data_Preparation_Note.docx` | DOCX | 14 tables | No | Final data handoff | Aggregation, missingness, cohort and V5 split methodology | Reviewed | `c0a6bd682606` |
| `python/01_build_modeling_dataset.py` | PY | 133 lines | Yes | Final data handoff | Seven raw tables to order-level aggregates and labels | Adapted under src/data_processing | `8c0a5f19c1bb` |
| `python/02_split_dataset_by_time.py` | PY | 136 lines | Yes | Final data handoff | Raw orders and mother table to maturity-aware splits with promise_days | Adapted under src/data_processing | `132ba29edced` |
| `python/03_label_whitelist_audit.py` | PY | 154 lines | Yes | Final data handoff | Calendar/timestamp label check and prediction-time field audit | Adapted under src/data_processing | `35093240bb93` |
| `数据集/modeling_dataset.csv` | CSV | 96,470 rows × 24 fields | No | Final data handoff | Final 24-field merge-first modeling table (fe327af6) | Regenerated from raw | `fe327af6cca5` |
| `数据集/test.csv` | CSV | 12,507 rows × 25 fields | No | Final data handoff | Final V5 split with promise_days | Regenerated from raw | `a5f93b73a883` |
| `数据集/train.csv` | CSV | 57,184 rows × 25 fields | No | Final data handoff | Final V5 split with promise_days | Regenerated from raw | `64917d91e3e0` |
| `数据集/valid.csv` | CSV | 13,519 rows × 25 fields | No | Final data handoff | Final V5 split with promise_days | Regenerated from raw | `497a1a1e9358` |

## Stage 2 EDA and Feature Engineering

Source folder `EDA and Feature Engineering`. 32 files.

| Source file | Type | Contents | Code | Version | Purpose and dependencies | Disposition | SHA-256 prefix |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `__MACOSX/._EDA and Feature Engineering` | Mac metadata | 163 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `0a7521a5d774` |
| `__MACOSX/EDA and Feature Engineering/._.DS_Store` | Mac metadata | 120 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `2f380f4a3d05` |
| `__MACOSX/EDA and Feature Engineering/._EDA&Feature Engineering.docx` | Mac metadata | 286 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `c45de1772061` |
| `__MACOSX/EDA and Feature Engineering/._EDA.ipynb` | Mac metadata | 219 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `d69d41d01142` |
| `__MACOSX/EDA and Feature Engineering/._feature_table.csv` | Mac metadata | 163 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `0a7521a5d774` |
| `__MACOSX/EDA and Feature Engineering/._modeling_dataset.csv` | Mac metadata | 253 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `b1f5a3babd33` |
| `__MACOSX/EDA and Feature Engineering/._processed` | Mac metadata | 163 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `0a7521a5d774` |
| `__MACOSX/EDA and Feature Engineering/._鏁版嵁娉勬紡瀹℃煡.md` | Mac metadata | 163 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `0a7521a5d774` |
| `__MACOSX/EDA and Feature Engineering/._鐗瑰緛宸ョ▼娓呭崟.md` | Mac metadata | 163 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `0a7521a5d774` |
| `__MACOSX/EDA and Feature Engineering/processed/._encoded_feature_names.csv` | Mac metadata | 276 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `4ec4e5666f95` |
| `__MACOSX/EDA and Feature Engineering/processed/._preprocessor.joblib` | Mac metadata | 163 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `0a7521a5d774` |
| `__MACOSX/EDA and Feature Engineering/processed/._test_metadata.csv` | Mac metadata | 276 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `51f0629ed46b` |
| `__MACOSX/EDA and Feature Engineering/processed/._test_processed.csv` | Mac metadata | 276 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `5dad1a7ac5cc` |
| `__MACOSX/EDA and Feature Engineering/processed/._train_metadata.csv` | Mac metadata | 276 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `cf7ce5671311` |
| `__MACOSX/EDA and Feature Engineering/processed/._train_processed.csv` | Mac metadata | 163 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `0a7521a5d774` |
| `__MACOSX/EDA and Feature Engineering/processed/._valid_metadata.csv` | Mac metadata | 163 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `0a7521a5d774` |
| `__MACOSX/EDA and Feature Engineering/processed/._valid_processed.csv` | Mac metadata | 276 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `b20993ed760c` |
| `EDA and Feature Engineering/.DS_Store` | Mac metadata | 6,148 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `d65165279105` |
| `EDA and Feature Engineering/EDA&Feature Engineering.docx` | DOCX | 1 tables | No | Historical report | EDA distributions and feature methods | Reviewed | `2287e5570d90` |
| `EDA and Feature Engineering/EDA.ipynb` | IPYNB | 16 code cells | Yes | Historical code | Historical EDA, calendar-label audit, 70%/85% cutoffs and 18-feature preprocessing | Adapted notebook | `bb365f59c3bb` |
| `EDA and Feature Engineering/feature_table.csv` | CSV | 96,470 rows × 18 fields | No | Historical duplicate | EDA 18-feature table before one-hot encoding | Regenerated by historical EDA | `f7ec17cb16b4` |
| `EDA and Feature Engineering/modeling_dataset.csv` | CSV | 96,470 rows × 24 fields | No | Historical duplicate | Shared 24-field modeling table used by earlier stages (096b24eb) | External historical data | `096b24eb2ba3` |
| `EDA and Feature Engineering/processed/encoded_feature_names.csv` | CSV | 154 rows × 1 fields | No | Historical duplicate | Historical encoded features or matching order labels used by the baseline | Regenerated by historical EDA | `dcb1ba3ebebc` |
| `EDA and Feature Engineering/processed/preprocessor.joblib` | JOBLIB | — | No | Historical duplicate | Legacy train-fitted preprocessing transformer | Regenerated by historical EDA | `33ba5f106741` |
| `EDA and Feature Engineering/processed/test_metadata.csv` | CSV | 14,471 rows × 2 fields | No | Historical duplicate | Historical encoded features or matching order labels used by the baseline | Regenerated by historical EDA | `f7b86ac0570f` |
| `EDA and Feature Engineering/processed/test_processed.csv` | CSV | 14,471 rows × 154 fields | No | Historical duplicate | Historical encoded features or matching order labels used by the baseline | Regenerated by historical EDA | `8ba1de0d5538` |
| `EDA and Feature Engineering/processed/train_metadata.csv` | CSV | 67,529 rows × 2 fields | No | Historical duplicate | Historical encoded features or matching order labels used by the baseline | Regenerated by historical EDA | `2e588b92a1ae` |
| `EDA and Feature Engineering/processed/train_processed.csv` | CSV | 67,529 rows × 154 fields | No | Historical duplicate | Historical encoded features or matching order labels used by the baseline | Regenerated by historical EDA | `750e6c8beb47` |
| `EDA and Feature Engineering/processed/valid_metadata.csv` | CSV | 14,470 rows × 2 fields | No | Historical duplicate | Historical encoded features or matching order labels used by the baseline | Regenerated by historical EDA | `744726fc6328` |
| `EDA and Feature Engineering/processed/valid_processed.csv` | CSV | 14,470 rows × 154 fields | No | Historical duplicate | Historical encoded features or matching order labels used by the baseline | Regenerated by historical EDA | `b668b881aefa` |
| `EDA and Feature Engineering/鏁版嵁娉勬紡瀹℃煡.md` | MD | 38 lines | No | Historical notes | Leakage review and field timing | Saved in references/eda | `505f5be4f672` |
| `EDA and Feature Engineering/鐗瑰緛宸ョ▼娓呭崟.md` | MD | 39 lines | No | Historical notes | EDA feature and encoding inventory | Saved in references/eda | `f395ef1169c4` |

## Stage 3 Basic Modeling

Source folder `base-modeling-6102`. 17 files.

| Source file | Type | Contents | Code | Version | Purpose and dependencies | Disposition | SHA-256 prefix |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `base-modeling-6102/baseline_balanced_logistic_regression.pkl` | PKL | — | No | Historical model | Serialized legacy estimator | Regenerable, excluded | `d44d2c600b59` |
| `base-modeling-6102/baseline_logistic_regression.pkl` | PKL | — | No | Historical model | Serialized legacy estimator | Regenerable, excluded | `51b160da1ebe` |
| `base-modeling-6102/baseline_modeling.py` | PY | 420 lines | Yes | Historical code | Uses four legacy processed matrices and label files to fit majority, distance and LR baselines | Kept in references/basic_modeling | `9aa8708f5bc6` |
| `base-modeling-6102/Brazilian_Ecommerce_Delivery_Delay_Prediction_Baseline_Modeling_Report_EN.docx` | DOCX | 8 tables | No | Historical report | Legacy baseline methods and validation results | Reviewed | `62801d3f4395` |
| `base-modeling-6102/feature_table.csv` | CSV | 96,470 rows × 18 fields | No | Historical duplicate | EDA 18-feature table before one-hot encoding | Regenerated by historical EDA | `f7ec17cb16b4` |
| `base-modeling-6102/modeling_dataset.csv` | CSV | 96,470 rows × 24 fields | No | Historical duplicate | Shared 24-field modeling table used by earlier stages (096b24eb) | External historical data | `096b24eb2ba3` |
| `base-modeling-6102/processed/encoded_feature_names.csv` | CSV | 154 rows × 1 fields | No | Historical duplicate | Historical encoded features or matching order labels used by the baseline | Regenerated by historical EDA | `dcb1ba3ebebc` |
| `base-modeling-6102/processed/preprocessor.joblib` | JOBLIB | — | No | Historical duplicate | Legacy train-fitted preprocessing transformer | Regenerated by historical EDA | `33ba5f106741` |
| `base-modeling-6102/processed/test_metadata.csv` | CSV | 14,471 rows × 2 fields | No | Historical duplicate | Historical encoded features or matching order labels used by the baseline | Regenerated by historical EDA | `f7b86ac0570f` |
| `base-modeling-6102/processed/test_processed.csv` | CSV | 14,471 rows × 154 fields | No | Historical duplicate | Historical encoded features or matching order labels used by the baseline | Regenerated by historical EDA | `8ba1de0d5538` |
| `base-modeling-6102/processed/train_metadata.csv` | CSV | 67,529 rows × 2 fields | No | Historical duplicate | Historical encoded features or matching order labels used by the baseline | Regenerated by historical EDA | `2e588b92a1ae` |
| `base-modeling-6102/processed/train_processed.csv` | CSV | 67,529 rows × 154 fields | No | Historical duplicate | Historical encoded features or matching order labels used by the baseline | Regenerated by historical EDA | `750e6c8beb47` |
| `base-modeling-6102/processed/valid_metadata.csv` | CSV | 14,470 rows × 2 fields | No | Historical duplicate | Historical encoded features or matching order labels used by the baseline | Regenerated by historical EDA | `744726fc6328` |
| `base-modeling-6102/processed/valid_processed.csv` | CSV | 14,470 rows × 154 fields | No | Historical duplicate | Historical encoded features or matching order labels used by the baseline | Regenerated by historical EDA | `b668b881aefa` |
| `base-modeling-6102/result/balanced_logistic_regression_coefficients.csv` | CSV | 154 rows × 3 fields | No | Historical result | Legacy Logistic Regression coefficients | Kept in references/basic_modeling/results | `b48d5996fed5` |
| `base-modeling-6102/result/baseline_model_comparison_validation.csv` | CSV | 6 rows × 8 fields | No | Historical result | Legacy validation comparison | Kept in references/basic_modeling/results | `2066ebf417ba` |
| `base-modeling-6102/result/logistic_regression_coefficients.csv` | CSV | 154 rows × 3 fields | No | Historical result | Legacy Logistic Regression coefficients | Kept in references/basic_modeling/results | `31767974308a` |

## Stage 4 Advanced Modeling

Source folder `advanced_modeling_final(1)`. 70 files.

| Source file | Type | Contents | Code | Version | Purpose and dependencies | Disposition | SHA-256 prefix |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `__MACOSX/advanced_modeling_final/._.DS_Store` | Mac metadata | 120 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `2f380f4a3d05` |
| `__MACOSX/advanced_modeling_final/._advanced_results_final` | Mac metadata | 263 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `3f5fd6cb9ea9` |
| `__MACOSX/advanced_modeling_final/._modeling_dataset.csv` | Mac metadata | 176 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `5d090769cadd` |
| `__MACOSX/advanced_modeling_final/._Olist_Advanced_Modeling_Final.ipynb` | Mac metadata | 319 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `f9d99301ffa2` |
| `__MACOSX/advanced_modeling_final/._杩涢樁寤烘ā妯″瀷璇勪及缁撴灉鎬荤粨.docx` | Mac metadata | 286 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `7c0c34737b80` |
| `__MACOSX/advanced_modeling_final/._杩涢樁寤烘ā闃舵浜ゆ帴璇存槑.md` | Mac metadata | 319 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `c175c08f2f10` |
| `__MACOSX/advanced_modeling_final/advanced_results_final/._.DS_Store` | Mac metadata | 120 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `2f380f4a3d05` |
| `__MACOSX/advanced_modeling_final/advanced_results_final/._ap_vs_complexity.png` | Mac metadata | 163 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `8918780028aa` |
| `__MACOSX/advanced_modeling_final/advanced_results_final/._cv_fold_scores.csv` | Mac metadata | 163 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `8918780028aa` |
| `__MACOSX/advanced_modeling_final/advanced_results_final/._experiment_manifest.json` | Mac metadata | 163 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `8918780028aa` |
| `__MACOSX/advanced_modeling_final/advanced_results_final/._model_complexity.csv` | Mac metadata | 163 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `8918780028aa` |
| `__MACOSX/advanced_modeling_final/advanced_results_final/._models` | Mac metadata | 163 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `8918780028aa` |
| `__MACOSX/advanced_modeling_final/advanced_results_final/._permutation_importance.csv` | Mac metadata | 163 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `8918780028aa` |
| `__MACOSX/advanced_modeling_final/advanced_results_final/._pr_comparison.png` | Mac metadata | 163 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `8918780028aa` |
| `__MACOSX/advanced_modeling_final/advanced_results_final/._split_audit.csv` | Mac metadata | 163 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `8918780028aa` |
| `__MACOSX/advanced_modeling_final/advanced_results_final/._test_metrics.csv` | Mac metadata | 163 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `8918780028aa` |
| `__MACOSX/advanced_modeling_final/advanced_results_final/._test_predictions.csv` | Mac metadata | 163 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `8918780028aa` |
| `__MACOSX/advanced_modeling_final/advanced_results_final/._validation_comparison.csv` | Mac metadata | 163 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `8918780028aa` |
| `__MACOSX/advanced_modeling_final/advanced_results_final/._validation_monthly_compare.csv` | Mac metadata | 163 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `8918780028aa` |
| `__MACOSX/advanced_modeling_final/advanced_results_final/._validation_predictions.csv` | Mac metadata | 163 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `8918780028aa` |
| `__MACOSX/advanced_modeling_final/advanced_results_final/models/._adaboost.joblib` | Mac metadata | 163 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `8918780028aa` |
| `__MACOSX/advanced_modeling_final/advanced_results_final/models/._catboost.joblib` | Mac metadata | 163 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `8918780028aa` |
| `__MACOSX/advanced_modeling_final/advanced_results_final/models/._decisiontree.joblib` | Mac metadata | 163 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `8918780028aa` |
| `__MACOSX/advanced_modeling_final/advanced_results_final/models/._lightgbm.joblib` | Mac metadata | 163 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `8918780028aa` |
| `__MACOSX/advanced_modeling_final/advanced_results_final/models/._logistic_regression.joblib` | Mac metadata | 163 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `8918780028aa` |
| `__MACOSX/advanced_modeling_final/advanced_results_final/models/._mlp_neural_network.joblib` | Mac metadata | 163 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `8918780028aa` |
| `__MACOSX/advanced_modeling_final/advanced_results_final/models/._randomforest.joblib` | Mac metadata | 163 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `8918780028aa` |
| `__MACOSX/advanced_modeling_final/advanced_results_final/models/._xgboost.joblib` | Mac metadata | 163 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `8918780028aa` |
| `advanced_modeling_final/.DS_Store` | Mac metadata | 10,244 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `df7ccc3a14d8` |
| `advanced_modeling_final/advanced_results_final/.DS_Store` | Mac metadata | 8,196 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `383276a0fa17` |
| `advanced_modeling_final/advanced_results_final/ap_vs_complexity.png` | PNG | 2340 × 900 pixels | No | Historical result | AP versus fit time and model size | Kept in references/advanced_modeling/results | `7a96bc75f6c5` |
| `advanced_modeling_final/advanced_results_final/cv_fold_scores.csv` | CSV | 42 rows × 6 fields | No | Historical result | Forward-CV candidate AP by fold | Kept in references/advanced_modeling/results | `d3fabe7e0b25` |
| `advanced_modeling_final/advanced_results_final/experiment_manifest.json` | JSON | 18 keys | No | Historical result | Input hashes, chosen candidates and environment | Kept in references/advanced_modeling/results | `eb1285382762` |
| `advanced_modeling_final/advanced_results_final/model_complexity.csv` | CSV | 8 rows × 7 fields | No | Historical result | Fit time, size and settings | Kept in references/advanced_modeling/results | `4be345ff3c16` |
| `advanced_modeling_final/advanced_results_final/models/adaboost.joblib` | JOBLIB | — | No | Historical model | Serialized historical estimator and feature/threshold metadata | Regenerable, excluded | `6c29bc1b2a0c` |
| `advanced_modeling_final/advanced_results_final/models/catboost.joblib` | JOBLIB | — | No | Historical model | Serialized historical estimator and feature/threshold metadata | Regenerable, excluded | `79da44ae0ed8` |
| `advanced_modeling_final/advanced_results_final/models/decisiontree.joblib` | JOBLIB | — | No | Historical model | Serialized historical estimator and feature/threshold metadata | Regenerable, excluded | `f44d2597cf09` |
| `advanced_modeling_final/advanced_results_final/models/lightgbm.joblib` | JOBLIB | — | No | Historical model | Serialized historical estimator and feature/threshold metadata | Regenerable, excluded | `8e1c2702d7cf` |
| `advanced_modeling_final/advanced_results_final/models/logistic_regression.joblib` | JOBLIB | — | No | Historical model | Serialized historical estimator and feature/threshold metadata | Regenerable, excluded | `fa41ebb8d302` |
| `advanced_modeling_final/advanced_results_final/models/mlp_neural_network.joblib` | JOBLIB | — | No | Historical model | Serialized historical estimator and feature/threshold metadata | Regenerable, excluded | `d9093d425012` |
| `advanced_modeling_final/advanced_results_final/models/randomforest.joblib` | JOBLIB | — | No | Historical model | Serialized historical estimator and feature/threshold metadata | Regenerable, excluded | `44a847d23081` |
| `advanced_modeling_final/advanced_results_final/models/xgboost.joblib` | JOBLIB | — | No | Historical model | Serialized historical estimator and feature/threshold metadata | Regenerable, excluded | `980fc1bac537` |
| `advanced_modeling_final/advanced_results_final/permutation_importance.csv` | CSV | 19 rows × 3 fields | No | Historical result | Historical CatBoost feature permutation | Kept in references/advanced_modeling/results | `024f0cf4089c` |
| `advanced_modeling_final/advanced_results_final/pr_comparison.png` | PNG | 1260 × 900 pixels | No | Historical result | Historical validation PR curve | Kept in references/advanced_modeling/results | `4ddd8d5030f2` |
| `advanced_modeling_final/advanced_results_final/split_audit.csv` | CSV | 3 rows × 9 fields | No | Historical result | Split boundaries, counts and label rates | Kept in references/advanced_modeling/results | `9a5b87f7d8a3` |
| `advanced_modeling_final/advanced_results_final/test_metrics.csv` | CSV | 8 rows × 15 fields | No | Historical result | Historical eight-model test metrics | Kept in references/advanced_modeling/results | `604d216a842a` |
| `advanced_modeling_final/advanced_results_final/test_predictions.csv` | CSV | 12,507 rows × 18 fields | No | Historical result | Per-order test scores, labels and flags | Kept in references/advanced_modeling/results | `1a59c257a2c1` |
| `advanced_modeling_final/advanced_results_final/validation_comparison.csv` | CSV | 8 rows × 16 fields | No | Historical result | Historical eight-model AP and threshold metrics | Kept in references/advanced_modeling/results | `7a0fde57a71c` |
| `advanced_modeling_final/advanced_results_final/validation_monthly_compare.csv` | CSV | 2 rows × 5 fields | No | Historical result | Historical validation AP by month | Kept in references/advanced_modeling/results | `2ed2ee23bb37` |
| `advanced_modeling_final/advanced_results_final/validation_predictions.csv` | CSV | 13,519 rows × 4 fields | No | Historical result | Per-order validation scores, labels and flags | Kept in references/advanced_modeling/results | `6931cdfab72e` |
| `advanced_modeling_final/modeling_dataset.csv` | CSV | 96,470 rows × 24 fields | No | Historical duplicate | Shared 24-field modeling table used by earlier stages (096b24eb) | External historical data | `096b24eb2ba3` |
| `advanced_modeling_final/Olist_Advanced_Modeling_Final.ipynb` | IPYNB | 12 code cells | Yes | Historical tuning code | Original eight-model grid and maturity-aware three-fold CV on historical inputs | Adapted notebook | `a52f98764900` |
| `advanced_modeling_final/杩涢樁寤烘ā妯″瀷璇勪及缁撴灉鎬荤粨.docx` | DOCX | 2 tables | No | Historical report | Pre-merge results and method rationale | Reviewed | `4c1dc7c77c49` |
| `advanced_modeling_final/杩涢樁寤烘ā闃舵浜ゆ帴璇存槑.md` | MD | 152 lines | Snippet | Historical handoff | Version and coordination notes, including legacy paths and source snippets | Kept as handoff.md | `ed5932f3e3c4` |
| `__MACOSX/advanced_modeling_final/σÄƒµò░µì«/._olist_customers_dataset.csv` | Mac metadata | 176 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `3deb786e02cf` |
| `__MACOSX/advanced_modeling_final/σÄƒµò░µì«/._olist_geolocation_dataset.csv` | Mac metadata | 176 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `3deb786e02cf` |
| `__MACOSX/advanced_modeling_final/σÄƒµò░µì«/._olist_order_items_dataset.csv` | Mac metadata | 176 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `3deb786e02cf` |
| `__MACOSX/advanced_modeling_final/σÄƒµò░µì«/._olist_order_payments_dataset.csv` | Mac metadata | 176 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `3deb786e02cf` |
| `__MACOSX/advanced_modeling_final/σÄƒµò░µì«/._olist_order_reviews_dataset.csv` | Mac metadata | 176 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `3deb786e02cf` |
| `__MACOSX/advanced_modeling_final/σÄƒµò░µì«/._olist_orders_dataset.csv` | Mac metadata | 176 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `3deb786e02cf` |
| `__MACOSX/advanced_modeling_final/σÄƒµò░µì«/._olist_products_dataset.csv` | Mac metadata | 176 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `3deb786e02cf` |
| `__MACOSX/advanced_modeling_final/σÄƒµò░µì«/._olist_sellers_dataset.csv` | Mac metadata | 176 bytes | No | Packaging residue | Finder/AppleDouble metadata | Excluded | `3deb786e02cf` |
| `advanced_modeling_final/σÄƒµò░µì«/olist_customers_dataset.csv` | CSV | 99,441 rows × 5 fields | No | Public raw table | Order-to-customer and location joins | External data | `983a422239e1` |
| `advanced_modeling_final/σÄƒµò░µì«/olist_geolocation_dataset.csv` | CSV | 1,000,163 rows × 5 fields | No | Public raw table | Postal and state distance reference | External data | `b514f6fc991b` |
| `advanced_modeling_final/σÄƒµò░µì«/olist_order_items_dataset.csv` | CSV | 112,650 rows × 7 fields | No | Public raw table | Item aggregation and main item | External data | `0bc4d068c4fe` |
| `advanced_modeling_final/σÄƒµò░µì«/olist_order_payments_dataset.csv` | CSV | 103,886 rows × 5 fields | No | Public raw table | Pre-model payment aggregates | External data | `4f713964f281` |
| `advanced_modeling_final/σÄƒµò░µì«/olist_order_reviews_dataset.csv` | CSV | 99,224 rows × 7 fields | No | Public raw table | Historical raw source. Review fields are excluded. | External data | `012b61c7593e` |
| `advanced_modeling_final/σÄƒµò░µì«/olist_orders_dataset.csv` | CSV | 99,441 rows × 8 fields | No | Public raw table | Calendar labels, promised window and maturity | External data | `8df58ef3d2d7` |
| `advanced_modeling_final/σÄƒµò░µì«/olist_products_dataset.csv` | CSV | 32,951 rows × 9 fields | No | Public raw table | Categories, dimensions and weights | External data | `3e6569628a17` |
| `advanced_modeling_final/σÄƒµò░µì«/olist_sellers_dataset.csv` | CSV | 3,095 rows × 4 fields | No | Public raw table | Main seller location | External data | `1f643d2b9503` |

## Stage 5 Model Evaluation

Source folder `Olist_V5_复现与汇报资料_1`. 22 files.

| Source file | Type | Contents | Code | Version | Purpose and dependencies | Disposition | SHA-256 prefix |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `evaluate_v5.py` | PY | 529 lines | Yes | Final code | Final source evaluator originally using two team archives | Adapted as scripts/evaluate_v5.py | `f620ed43b050` |
| `README.md` | MD | 27 lines | Snippet | Final source guide | Model evaluation setup and output guide | Integrated into README | `e31d7e3a7d75` |
| `requirements.txt` | TXT | 9 lines | No | Final dependency list | Pinned versions from source refit | Kept with Windows LightGBM pin | `093f93f7efd8` |
| `results/01_test_pr_calibration.png` | PNG | 2585 × 975 pixels | No | Final result | Test PR and calibration curves | Kept in outputs/model_results | `01e25e974619` |
| `results/02_validation_shap.png` | PNG | 2585 × 1022 pixels | No | Final result | CatBoost validation SHAP plots | Kept in outputs/model_results | `8242c4fb0071` |
| `results/audit_metadata.json` | JSON | 20 keys | No | Final result | Version, hashes, thresholds, bootstrap seed and package versions | Kept in outputs/model_results | `9d6ddafa3f32` |
| `results/calibration_deciles.csv` | CSV | 40 rows × 6 fields | No | Final result | Observed and mean predicted rates by decile | Kept in outputs/model_results | `2dfc4071077c` |
| `results/catboost_threshold_sensitivity.csv` | CSV | 10 rows × 15 fields | No | Final result | Confusion counts by CatBoost threshold | Kept in outputs/model_results | `cb8bd99ced25` |
| `results/history/test_candidates.csv` | CSV | 8 rows × 16 fields | No | Historical result | Eight-model test metrics | Kept in outputs/model_results | `077047b8ff3a` |
| `results/history/validation_candidates.csv` | CSV | 8 rows × 17 fields | No | Historical result | Eight-model validation metrics and thresholds | Kept in outputs/model_results | `588d14f2d185` |
| `results/paired_bootstrap_test.csv` | CSV | 12 rows × 6 fields | No | Final result | Paired order and block bootstrap intervals | Kept in outputs/model_results | `0de2daba7579` |
| `results/split_audit.csv` | CSV | 3 rows × 12 fields | No | Final result | Split boundaries, counts and label rates | Kept in outputs/model_results | `0344ddb8158b` |
| `results/test_candidates.csv` | CSV | 8 rows × 30 fields | No | Final result | Eight-model test metrics | Kept in outputs/model_results | `2d67ed12059b` |
| `results/test_late_severity.csv` | CSV | 8 rows × 7 fields | No | Final result | Recall by observed delay band | Kept in outputs/model_results | `7f1dd3a0cf7f` |
| `results/test_predictions.csv` | CSV | 12,507 rows × 18 fields | No | Final result | Per-order test scores, labels and flags | Kept in outputs/model_results | `896c3c729226` |
| `results/test_slices.csv` | CSV | 34 rows × 32 fields | No | Final result | Test metrics by cohort | Kept in outputs/model_results | `3220d968ead9` |
| `results/validation_candidates.csv` | CSV | 8 rows × 30 fields | No | Final result | Eight-model validation metrics and thresholds | Kept in outputs/model_results | `da47a0f3ff0e` |
| `results/validation_monthly.csv` | CSV | 4 rows × 32 fields | No | Final result | Validation metrics by month | Kept in outputs/model_results | `d5fef59ffe05` |
| `results/validation_permutation_importance.csv` | CSV | 19 rows × 4 fields | No | Final result | CatBoost validation AP under feature permutation | Kept in outputs/model_results | `742942fb6f96` |
| `results/validation_predictions.csv` | CSV | 13,519 rows × 18 fields | No | Final result | Per-order validation scores, labels and flags | Kept in outputs/model_results | `01d2f728f570` |
| `results/validation_shap_importance.csv` | CSV | 19 rows × 3 fields | No | Final result | Mean absolute CatBoost SHAP by feature | Kept in outputs/model_results | `338526cb090a` |
| `results/validation_shap_promise_median.csv` | CSV | 42 rows × 4 fields | No | Final result | Promise-window SHAP by day | Kept in outputs/model_results | `26809161fda9` |

## Final Report and Original Source Archives

| File | Type | Contents and use | Disposition | SHA-256 prefix |
| --- | --- | --- | --- | --- |
| `6102_final_report_v1.docx` | DOCX | Final design, eight-model results and distinct business back-test, 11 tables | Reviewed, external source | `889fa5313c3b` |
| `ml_data_jinyi.zip` | ZIP | Data handoff with final modeling table and split exports, 8 file entries | Reviewed, external source | `ed1b1e29f625` |
| `advanced_modeling_final(1).zip` | ZIP | Original advanced handoff and raw tables, 73 file entries | Reviewed, external source | `450e088806b0` |
