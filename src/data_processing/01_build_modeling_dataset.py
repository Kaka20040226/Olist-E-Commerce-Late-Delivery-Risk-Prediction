"""Merge raw records at their natural grain, then derive order-level fields."""
import argparse
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

from .raw_tables import archive_member


PURCHASE = 'order_purchase_timestamp'
ACTUAL = 'order_delivered_customer_date'
ESTIMATED = 'order_estimated_delivery_date'
DIMENSIONS = ['product_length_cm', 'product_height_cm', 'product_width_cm']


def build(raw_archive):
    with ZipFile(raw_archive) as archive:
        # Read the original columns directly from the archive.
        def read(table, cols):
            filename = f'olist_{table}_dataset.csv'
            with archive.open(archive_member(archive, filename)) as handle:
                return pd.read_csv(handle, usecols=cols)

        orders = read('orders', ['order_id', 'customer_id', 'order_status', PURCHASE, ACTUAL, ESTIMATED])
        items = read('order_items', ['order_id','order_item_id','product_id','seller_id','price','freight_value'])
        products = read('products', ['product_id', 'product_category_name', 'product_weight_g', *DIMENSIONS])
        customers = read('customers', ['customer_id', 'customer_zip_code_prefix', 'customer_city', 'customer_state'])
        sellers = read('sellers', ['seller_id', 'seller_zip_code_prefix', 'seller_city', 'seller_state'])
        payments = read('order_payments', ['order_id', 'payment_sequential', 'payment_type',
                                          'payment_installments', 'payment_value'])
        geo = read('geolocation', ['geolocation_zip_code_prefix', 'geolocation_lat', 'geolocation_lng',
                                   'geolocation_city', 'geolocation_state'])

    # Keep item-level and payment-level records in separate joins to preserve both grains.
    item_detail = (orders[['order_id', 'customer_id']].merge(items, on='order_id', how='left', validate='one_to_many')
                   .merge(products, on='product_id', how='left', validate='many_to_one')
                   .merge(customers, on='customer_id', how='left', validate='many_to_one')
                   .merge(sellers, on='seller_id', how='left', validate='many_to_one'))
    payment_detail = orders[['order_id']].merge(payments, on='order_id', how='left', validate='one_to_many')
    if items.duplicated(['order_id', 'order_item_id']).any():
        raise ValueError('Duplicate item keys')
    if payments.duplicated(['order_id', 'payment_sequential']).any():
        raise ValueError('Duplicate payment keys')

    # After the joins, select the study sample and compute the calendar-date label.
    delivery = pd.to_datetime(orders[ACTUAL], errors='coerce')
    estimate = pd.to_datetime(orders[ESTIMATED], errors='coerce')
    eligible = orders.order_status.eq('delivered') & delivery.notna() & estimate.notna()
    dataset = orders.loc[eligible, ['order_id', PURCHASE]].copy()
    dataset['is_late'] = delivery[eligible].dt.normalize().gt(estimate[eligible].dt.normalize()).astype(int)
    item_detail = item_detail.loc[item_detail.order_item_id.notna() & item_detail.order_id.isin(dataset.order_id)].copy()
    payment_detail = payment_detail.loc[payment_detail.payment_sequential.notna()
                                        & payment_detail.order_id.isin(dataset.order_id)].copy()
    item_detail['product_category_name'] = item_detail.product_category_name.fillna('unknown')
    item_detail['product_weight_g'] = item_detail.product_weight_g.where(item_detail.product_weight_g.gt(0))
    item_detail['item_volume_cm3'] = item_detail[DIMENSIONS].prod(axis=1, skipna=False)
    item_detail['item_value'] = item_detail.price + item_detail.freight_value

    by_order = item_detail.groupby('order_id', sort=False)
    aggregated = by_order.agg(
        item_count=('order_item_id','size'), distinct_product_count=('product_id','nunique'),
        distinct_seller_count=('seller_id','nunique'), total_price=('price','sum'),
        total_freight=('freight_value','sum'), total_item_value=('item_value','sum'),
        category_count=('product_category_name','nunique'),
    )
    # A total is known when each item contributes a known value.
    for source, target in [('product_weight_g','total_weight_g'), ('item_volume_cm3','total_volume_cm3')]:
        values = by_order[source]
        aggregated[target] = values.sum().where(values.count().eq(aggregated.item_count))
    main_item = (item_detail.sort_values(['order_id', 'price', 'order_item_id'], ascending=[True, False, True])
                 .drop_duplicates('order_id').rename(columns={'product_category_name':'main_category'}))
    item_fields = ['order_id','main_category','seller_zip_code_prefix','seller_city','seller_state']
    customer_fields = ['order_id','customer_zip_code_prefix','customer_city','customer_state']
    customer_by_order = item_detail[customer_fields].drop_duplicates('order_id')

    by_payment_order = payment_detail.groupby('order_id', sort=False)
    payment_aggregated = by_payment_order.agg(payment_count=('payment_sequential','size'),
                                              total_installments=('payment_installments','max'),
                                              total_payment_value=('payment_value','sum'))
    main_payment = (payment_detail.sort_values(['order_id','payment_value','payment_sequential'],
                                               ascending=[True,False,True])
                    .drop_duplicates('order_id')[['order_id','payment_type']]
                    .rename(columns={'payment_type':'main_payment_type'}))
    dataset = (dataset.join(aggregated, on='order_id', validate='one_to_one')
               .merge(main_item[item_fields], on='order_id', how='left', validate='one_to_one')
               .merge(customer_by_order, on='order_id', how='left', validate='one_to_one')
               .join(payment_aggregated, on='order_id', validate='one_to_one')
               .merge(main_payment, on='order_id', how='left', validate='one_to_one'))
    dataset['payment_count'] = dataset.payment_count.fillna(0).astype(int)
    dataset['main_payment_type'] = dataset.main_payment_type.fillna('unknown')

    # The separate postal reference contains coordinates and state codes only.
    # Resolve duplicate reference rows before attaching coordinates to each order.
    reference = geo.drop_duplicates().groupby('geolocation_zip_code_prefix').agg(
        lat=('geolocation_lat','mean'), lng=('geolocation_lng','mean'),
        state=('geolocation_state','first'))
    states = reference.groupby('state')[['lat','lng']].mean()
    coord = {}
    for party in ('customer','seller'):
        for axis in ('lat','lng'):
            postal_coord = dataset[f'{party}_zip_code_prefix'].map(reference[axis])
            coord[party, axis] = np.radians(postal_coord.fillna(dataset[f'{party}_state'].map(states[axis])))
    lat1, lat2 = coord['customer','lat'], coord['seller','lat']
    dlon = coord['seller','lng'] - coord['customer','lng']
    haversine = np.sin((lat2-lat1)/2)**2 + np.cos(lat1)*np.cos(lat2)*np.sin(dlon/2)**2
    dataset['seller_customer_distance_km'] = 6371.0 * 2 * np.arcsin(np.sqrt(haversine.clip(0,1)))

    return dataset[['order_id','is_late',PURCHASE,'item_count','distinct_product_count','distinct_seller_count',
                    'total_price','total_freight','total_item_value','total_weight_g','total_volume_cm3',
                    'main_category','category_count','payment_count','main_payment_type','total_installments',
                    'total_payment_value','customer_zip_code_prefix','customer_city','customer_state',
                    'seller_zip_code_prefix','seller_city','seller_state','seller_customer_distance_km']]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw-zip', required=True, type=Path, help='ZIP containing the original Olist tables')
    parser.add_argument('--output', type=Path,
                        default=Path(__file__).resolve().parents[2] / 'data' / 'processed' / 'modeling_dataset.csv')
    args = parser.parse_args()
    dataset = build(args.raw_zip)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    dataset.to_csv(args.output, index=False)
    print(f'{len(dataset):,} orders, {int(dataset.is_late.sum()):,} late')
    print(dataset[['total_weight_g','total_volume_cm3']].isna().sum().to_string())


if __name__ == '__main__':
    main()
