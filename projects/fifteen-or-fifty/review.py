"""Evaluate a labelled export. Quantities are whole units and price is INR per unit."""
import argparse
import csv
import json
from decimal import Decimal, InvalidOperation
from replay import replay


def read_orders(stream):
    reader = csv.reader(stream)
    if next(reader, []) != ['id','spoken','draft','usual','price','score']:
        raise ValueError('Expected the header from orders.csv')
    rows, seen = [], set()
    for number, row in enumerate(reader, 2):
        try:
            key, spoken, draft, usual, price, score = row
            counts = [int(x) for x in (spoken,draft,usual,price)]
            if not key.strip() or key in seen or min(counts) < 1 or not 0 <= Decimal(score) <= 1:
                raise ValueError()
        except (ValueError, InvalidOperation):
            raise ValueError(f'Invalid or duplicate order on row {number}') from None
        rows.append((key,*counts,score))
        seen.add(key)
    if not rows:
        raise ValueError('No orders')
    return rows


def audit(rows, cutoff):
    if cutoff < 1:
        raise ValueError('Use a positive threshold')
    report = []
    for row in rows:
        asked, _, missed, gap = replay('combined', cutoff, [row])
        report.append(dict(id=row[0], confirm=bool(asked), missed=bool(missed), gap_inr=gap))
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('file')
    parser.add_argument('--cutoff', type=int, default=5000)
    args = parser.parse_args()
    try:
        with open(args.file, encoding='utf-8-sig', newline='') as source:
            print(json.dumps(audit(read_orders(source),args.cutoff), indent=2))
    except (OSError,ValueError,csv.Error) as exc:
        parser.error(str(exc))
