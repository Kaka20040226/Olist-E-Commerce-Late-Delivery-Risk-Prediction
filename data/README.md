# Olist Data

Download the Brazilian E-Commerce Public Dataset by Olist from Kaggle. Save the downloaded ZIP as `data/raw/olist.zip` at the project root. An alternative path can be passed to `python scripts/run_pipeline.py --raw-zip PATH`. [Kaggle dataset and field definitions](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)

The pipeline reads the following filenames at the root of the archive or in a nested directory. Each filename must appear once.

- `olist_orders_dataset.csv`
- `olist_order_items_dataset.csv`
- `olist_products_dataset.csv`
- `olist_customers_dataset.csv`
- `olist_sellers_dataset.csv`
- `olist_order_payments_dataset.csv`
- `olist_geolocation_dataset.csv`

The stage 1 builder keeps item and payment joins at their natural grain, then aggregates them separately to one row per order. A package total is missing when any item's value is unavailable. Postal-prefix reference coordinates provide the distance estimate, with a state-level fallback. The evaluator verifies the raw orders checksum and checks labels, split membership, relative order, and promised windows against the prepared tables.

The default pipeline rebuilds all intermediate tables under `outputs/reproduced/processed/`. Its input is the public raw archive. The original Stage 4 team ZIP includes the same seven tables and also works with `--raw-zip`. For optional historical notebooks, see the distinct setup instructions in `references/README.md`.

