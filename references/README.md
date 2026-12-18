# Historical Workflows

The Stage 2 and Stage 3 handoffs used the historical 24-column modeling table with hash prefix `096b24eb`. The legacy 70%/85% split and encoded features belong to those experiments. The Stage 4 notebook uses the maturity-aware split and final 19-feature design on that same historical table. The final merge-first refit uses the revised Stage 1 table and the selected Stage 4 configurations.

To run the historical notebooks, extract the Stage 4 `modeling_dataset.csv` into a working directory. Extract `olist_orders_dataset.csv` and `olist_order_items_dataset.csv` from the public dataset into its `Dataset/` subdirectory. Copy the notebooks into the working directory and open them from there in Jupyter with the project environment.

- Run `02_EDA_Feature_Engineering_Historical.ipynb` for historical exploration and generation of `processed/`. The optional interactive state map requires `requests`, `geemap`, internet access, and the environment variable `OLIST_RENDER_MAP=1`.
- Run the historical `baseline_modeling.py` from the generated `processed/` directory. It reads the aligned train and validation feature/metadata CSVs and writes its comparison, coefficients and fitted estimators into that working directory.
- Run `04_Advanced_Modeling_PreMerge_Historical.ipynb` for the original candidate grid, temporal CV, model refits, diagnostics, and historical predictions. The notebook writes its own `advanced_results_final/` directory. The supplied historical diagnostics live in `advanced_modeling/results/`.

`outputs/model_results/history/` contains the historical comparison CSVs as delivered in the final evaluation handoff. The main pipeline writes fresh outputs to the selected output directory.


The historical Windows rerun completed with different candidate selection and scores. See [Reproducibility Check](../REPRODUCIBILITY_CHECK.md) for the observed differences.
