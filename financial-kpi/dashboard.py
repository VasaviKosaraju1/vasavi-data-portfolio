"""Generate synthetic orders, query monthly KPIs, and build the dashboard."""
import argparse
import csv
import json
import random
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REGIONS = ("East", "Central", "West")


def generate(seed):
    rng = random.Random(seed)
    for month in range(1, 13):
        for index, region in enumerate(REGIONS):
            for order in range(22 + 2 * month + 5 * index):
                gross = rng.randrange(2500, 30001)
                refund = gross if rng.random() < 0.06 + 0.02 * index else 0
                yield (f"{month}-{index}-{order}", f"2025-{month:02}-15",
                       region, gross, refund, gross * 62 // 100)


def build(output, seed=42):
    output.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(":memory:") as connection:
        connection.execute("""
            create table orders (
                order_id text primary key, order_date text not null, region text not null,
                gross_cents integer not null check(gross_cents > 0),
                refund_cents integer not null check(refund_cents between 0 and gross_cents),
                cost_cents integer not null check(cost_cents >= 0)
            )
        """)
        connection.executemany("insert into orders values (?, ?, ?, ?, ?, ?)", generate(seed))
        connection.row_factory = sqlite3.Row
        orders = [dict(row) for row in connection.execute("select * from orders")]
        metrics = [dict(row) for row in connection.execute((ROOT / "metrics.sql").read_text())]

    for name, rows in (("orders", orders), ("monthly_kpis", metrics)):
        with (output / f"{name}.csv").open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)
    template = (ROOT / "dashboard.template.html").read_text()
    (output / "dashboard.html").write_text(template.replace("__KPI_DATA__", json.dumps(metrics)))
    print(f"{len(orders)} synthetic orders, {len(metrics)} month-region rows, "
          f"{sum(row['net_cents'] for row in metrics):,} net cents")
    return metrics


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("runtime"))
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    build(args.output, args.seed)
