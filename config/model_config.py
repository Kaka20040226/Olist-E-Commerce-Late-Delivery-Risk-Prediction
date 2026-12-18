"""Final V5 analysis configuration shared by preprocessing and evaluation."""

CB = "CatBoost"
LR = "Logistic Regression"
SPLITS = {
    "train": (None, "2018-03-02", "2018-04-01"),
    "valid": ("2018-04-01", "2018-06-01", "2018-07-01"),
    "test": ("2018-07-01", None, None),
}
EXPECTED_COUNTS = {"train": (57585, 57184, 3469), "valid": (13547, 13519, 728), "test": (12507, 12507, 601)}
NUMERIC = [
    "item_count", "distinct_product_count", "distinct_seller_count", "total_price",
    "total_freight", "total_weight_g", "total_volume_cm3", "category_count",
    "seller_customer_distance_km", "purchase_year", "purchase_hour", "is_weekend",
    "same_state", "promise_days",
]
CATEGORICAL = ["main_category", "purchase_month", "purchase_weekday", "cust_region", "sell_region"]
FEATURES = NUMERIC + CATEGORICAL
LOG_COLUMNS = ["total_price", "total_freight", "total_weight_g", "total_volume_cm3", "seller_customer_distance_km"]
FORMAL_HASH = "fe327af6cca5fb5be4ad3d02714b100e523ce6d007d1d1337539b0397d3f70fa"
SOURCE_CHOICES = {
    LR: 0, "DecisionTree": 1, "RandomForest": 0, "XGBoost": 2,
    "LightGBM": 1, CB: 0, "AdaBoost": 0, "MLP Neural Network": 0,
}
REGION = {
    state: region
    for region, states in {
        "SE": "SP RJ ES MG", "S": "PR SC RS", "NE": "BA PE CE MA PB RN AL SE PI",
        "CO": "GO DF MT MS", "N": "TO PA AM RR AP RO AC",
    }.items()
    for state in states.split()
}
COLORS = {CB: "#146D70", LR: "#AB592A"}
SEED = 42
ISOLATION_DAYS = 30
EXPECTED_ORDERS_HASH = "8df58ef3d2d7e9944010f7beecd9b75367f5588ec6e3c91cec19ae3345ef9ecf"
