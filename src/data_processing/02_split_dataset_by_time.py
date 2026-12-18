# -*- coding: utf-8 -*-
"""Olist v5 时间切分、日期级标签复核与 promise_days 派生。

切分边界和标签成熟判定与 Olist_Advanced_Modeling_Final.ipynb 一致。
原始送达字段仅在内存中用于核验标签、计算下单时已知的承诺时效和判定成熟度。
"""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

import pandas as pd


from config.model_config import ISOLATION_DAYS, SPLITS

from .raw_tables import archive_member

SPLIT_BOUNDARIES = {
    name: dict(zip(("purchase_start", "purchase_end", "label_cutoff"), bounds))
    for name, bounds in SPLITS.items()
}
PURCHASE = 'order_purchase_timestamp'
DELIVERED = 'order_delivered_customer_date'
ESTIMATED = 'order_estimated_delivery_date'


def main():
    data_dir = Path(__file__).resolve().parents[2] / 'data' / 'processed'
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dataset', type=Path, default=data_dir / 'modeling_dataset.csv')
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--raw-zip', type=Path, help='ZIP containing olist_orders_dataset.csv')
    source.add_argument('--orders', type=Path, help='Path to the extracted olist_orders_dataset.csv')
    parser.add_argument('--output-dir', type=Path, default=data_dir)
    parser.add_argument('--audit-dir', type=Path, help='Optional output directory for audit files')
    args = parser.parse_args()

    dataset = pd.read_csv(args.dataset)
    order_columns = ['order_id', 'order_status', PURCHASE, DELIVERED, ESTIMATED]
    if args.raw_zip is not None:
        with ZipFile(args.raw_zip) as archive:
            with archive.open(archive_member(archive, 'olist_orders_dataset.csv')) as member:
                orders = pd.read_csv(member, usecols=order_columns)
    else:
        orders = pd.read_csv(args.orders, usecols=order_columns)
    orders_source = args.raw_zip or args.orders
    for source, frame in ((args.dataset, dataset), (orders_source, orders)):
        if frame.order_id.isna().any() or not frame.order_id.is_unique:
            raise ValueError(f'{source}: order_id 必须非空且唯一')

    for col in (PURCHASE, DELIVERED, ESTIMATED):
        orders[col] = pd.to_datetime(orders[col], errors='coerce')
    eligible = orders.loc[orders.order_status.eq('delivered') & orders[[DELIVERED, ESTIMATED]].notna().all(axis=1)]
    matched = dataset[['order_id', 'is_late', PURCHASE]].merge(
        eligible[['order_id', PURCHASE, DELIVERED, ESTIMATED]], on='order_id',
        how='left', validate='one_to_one', suffixes=('', '_raw'))
    if len(matched) != len(eligible) or matched[DELIVERED].isna().any():
        raise ValueError('母表订单范围与原表中的已送达且日期完整的订单不一致')
    purchase = pd.to_datetime(matched[PURCHASE], errors='raise')
    if purchase.isna().any() or purchase.ne(matched[f'{PURCHASE}_raw']).any():
        raise ValueError('母表下单时间存在缺失或与原表不一致')

    delivery, estimated = matched[DELIVERED], matched[ESTIMATED]
    date_late = delivery.dt.normalize().gt(estimated.dt.normalize())
    timestamp_late = delivery.gt(estimated)
    mismatch = matched.is_late.isna() | matched.is_late.ne(date_late.astype(int))
    if mismatch.any():
        raise ValueError(f'is_late 与日期级定义不符: {int(mismatch.sum())} 单')
    promise_days = estimated.dt.normalize().sub(purchase.dt.normalize()).dt.days

    # 三个窗口均遵循 Notebook 的左闭右开边界。训练和验证另用实际送达时间过滤。
    dataset['promise_days'] = promise_days
    split_frames, audit_rows, split_summary = {}, [], {}
    for name, cfg in SPLIT_BOUNDARIES.items():
        candidate = pd.Series(True, index=purchase.index)
        start, end, cutoff = cfg['purchase_start'], cfg['purchase_end'], cfg['label_cutoff']
        if start is not None:
            candidate &= purchase.ge(pd.Timestamp(start))
        if end is not None:
            candidate &= purchase.lt(pd.Timestamp(end))
        keep = candidate if cutoff is None else candidate & delivery.lt(pd.Timestamp(cutoff))
        split_frames[name] = dataset.loc[keep]
        n_candidates, n_kept = int(candidate.sum()), int(keep.sum())
        split_summary[name] = {'n': n_kept, 'candidates': n_candidates,
                               'dropped_unmatured': n_candidates - n_kept}
        audit_rows.append({
            'Split': name, 'Purchase_start': start, 'Purchase_end': end,
            'Label_cutoff': cutoff if cutoff is not None else 'NOT_USED',
            'Candidates': n_candidates, 'Kept': n_kept,
            'Dropped_unmatured': n_candidates - n_kept,
            'Late_rate_date_label': date_late[keep].mean(),
            'Late_rate_timestamp_label': timestamp_late[keep].mean(),
        })

    args.output_dir.mkdir(parents=True, exist_ok=True)
    for name, frame in split_frames.items():
        frame.to_csv(args.output_dir / f'{name}.csv', index=False)
    audit = pd.DataFrame(audit_rows)
    if args.audit_dir is not None:
        if args.raw_zip is not None:
            with ZipFile(args.raw_zip) as archive:
                with archive.open(archive_member(archive, 'olist_orders_dataset.csv')) as member:
                    orders_hash = hashlib.file_digest(member, 'sha256').hexdigest()
        else:
            orders_hash = hashlib.sha256(args.orders.read_bytes()).hexdigest()
        summary = {
            'split_version': 'v5',
            'isolation_days': ISOLATION_DAYS,
            'split_boundaries': SPLIT_BOUNDARIES,
            'label_criterion': 'actual delivery calendar date > estimated delivery calendar date',
            'label_audit': {
                'n': len(dataset), 'date_late': int(date_late.sum()),
                'date_late_rate': float(date_late.mean()),
                'timestamp_late': int(timestamp_late.sum()),
                'timestamp_late_rate': float(timestamp_late.mean()),
                'same_day_timestamp_only_late': int((timestamp_late & ~date_late).sum()),
                'row_mismatches': int(mismatch.sum()),
            },
            'promise_days_missing': int(promise_days.isna().sum()),
            'outside_purchase_windows': len(dataset) - sum(row['Candidates'] for row in audit_rows),
            'splits': split_summary,
            'input_hashes': {
                'modeling_dataset.csv': hashlib.sha256(args.dataset.read_bytes()).hexdigest(),
                'olist_orders_dataset.csv': orders_hash,
            },
        }
        args.audit_dir.mkdir(parents=True, exist_ok=True)
        audit.to_csv(args.audit_dir / 'split_audit.csv', index=False)
        (args.audit_dir / 'time_split_summary.json').write_text(
            json.dumps(summary, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print(audit.to_string(index=False))
    print(f"is_late 逐单复算: {len(dataset):,} 单，{date_late.sum():,} 单迟到，差异 {mismatch.sum()} 单")


if __name__ == '__main__':
    main()
