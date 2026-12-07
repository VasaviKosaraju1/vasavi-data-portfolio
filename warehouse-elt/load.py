"""Load an S3 object into the DuckDB raw schema as one atomic snapshot."""
import tempfile
from pathlib import Path

import duckdb

from generate import BUCKET, KEY, client

ROOT = Path(__file__).resolve().parent


def load():
    runtime = ROOT / "runtime"
    runtime.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as folder:
        incoming = Path(folder) / "orders.csv"
        client().download_file(BUCKET, KEY, str(incoming))
        with duckdb.connect(str(runtime / "warehouse.duckdb")) as connection:
            connection.execute("create schema if not exists raw")
            connection.execute("""
                create or replace table raw.orders as
                select order_id, order_date, customer_id, status, amount_cents
                from read_csv(?, header = true, auto_detect = false, columns = {
                    'order_id': 'bigint', 'order_date': 'date', 'customer_id': 'varchar',
                    'status': 'varchar', 'amount_cents': 'bigint'
                })
            """, [str(incoming)])
            print("Raw orders:", connection.execute("select count(*) from raw.orders").fetchone()[0])


if __name__ == "__main__":
    load()
