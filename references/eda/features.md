# 特征工程清单

清洗表及建模表共 96,470 单；18 个基础字段先统一保存在一张 `feature_table.csv` 中，进阶建模阶段新增 `promise_days` 后共 19 个特征工程输入，再按购买时间切分并进入仅训练集拟合的预处理流程。`order_id`、`order_purchase_timestamp`、`is_late`、`split` 为元数据或标签，不进入 X。

| 字段 | 含义 | 类型 | 可用时点 | 处理 |
|---|---|---|---|---|
| item_count | 商品明细行数 | 计数 | 下单时购物车 | 保留 |
| distinct_product_count | 不同商品数 | 计数 | 下单时购物车 | 保留 |
| distinct_seller_count | 不同卖家数 | 计数 | 下单时购物车 | 保留 |
| category_count | 不同商品类别数 | 计数 | 下单时购物车 | 保留；缺失类别由上游清洗填补 |
| total_price | 商品总价 | 数值 | 下单金额 | 保留；进入模型前 log1p |
| total_freight | 运费总额 | 数值 | 下单报价 | 保留；进入模型前 log1p；须确认报价快照 |
| total_weight_g | 商品总重量 | 数值 | 商品目录 | 保留；进入模型前 log1p；上游曾全局填补少量规格 |
| total_volume_cm3 | 商品总体积 | 数值 | 商品目录 | 保留；进入模型前 log1p；上游曾全局填补少量规格 |
| seller_customer_distance_km | 卖家至买家距离 | 数值 | 地址及卖家位置 | 保留；进入模型前 log1p；上游存在州中心回退 |
| same_state | 收货州与主卖家州相同 | 二元 | 下单地址 | 保留 |
| purchase_year | 购买年份 | 数值 | 下单时间 | 保留 |
| purchase_hour | 购买小时 | 数值 | 下单时间 | 保留 |
| is_weekend | 周末下单 | 二元 | 下单时间 | 保留 |
| purchase_month | 购买月份 | 类别 | 下单时间 | 训练集 one-hot |
| purchase_weekday | 购买星期 | 类别 | 下单时间 | 训练集 one-hot |
| main_category | 订单主类别 | 类别 | 商品明细 | 训练集 one-hot |
| customer_state | 收货州 | 类别 | 下单地址 | 训练集 one-hot；须确认历史快照 |
| seller_state | 主卖家州 | 类别 | 卖家位置 | 训练集 one-hot；须确认历史快照 |
| promise_days | 承诺时效（预计送达日 − 下单日，按日历日计） | 数值 | 下单时展示给客户 | 保留；进阶建模阶段纳入 X |

## 编码与异常值

金额、运费、重量、体积和距离使用 log1p。数值缺失由训练集拟合的中位数填补，并保留缺失指示变量；类别缺失以 `missing` 填补。类别使用训练集拟合的 one-hot，`handle_unknown=ignore`；EDA 编码后为 154 列，验证集和测试集形状一致。未进行标准化，也未使用 `min_frequency=50`。

EDA 数值审计未发现负值；卖家—客户距离超过 4,000 km 的 4 单需人工复核。不按异常值删单。

预处理器仅在训练集上 `fit`，验证集和测试集只调用 `transform`。最终交付物位于 `processed/`：`train_processed.csv`、`valid_processed.csv`、`test_processed.csv` 为列顺序完全一致的 154 维矩阵，`preprocessor.joblib` 为可复用预处理器，`encoded_feature_names.csv` 保存特征名；对应标签与订单标识分别保存在三个 `*_metadata.csv` 文件中。

## 不作为输入

付款聚合字段、订单及送达事件、评论/评分、实际配送时长、卖家 ID、城市与邮编、`total_item_value` 均不进入 X。高基数城市/邮编和卖家 ID 只用于探索性分析或审计。`total_item_value` 与 `total_price + total_freight` 冗余。

进阶建模阶段新增衍生特征 `promise_days`（预计送达日期 − 下单日期，按日历日计）。预计送达日期在下单时即已告知客户，因此该特征属于下单时可得信息，允许作为模型输入；此处禁用的是送达**事件本身**（实际送达日期、配送时长等事后字段），不包含由预计送达日期派生的承诺时效特征。
