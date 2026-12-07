"""Verify the fixture mart through its published SQL interface."""
import duckdb

with duckdb.connect("runtime/warehouse.duckdb", read_only=True) as connection:
    rows = connection.execute("""
        select cast(order_date as varchar), paid_orders, purchasing_customers, revenue_cents
        from analytics.fct_daily_sales order by order_date
    """).fetchall()

assert rows == [("2025-01-01", 1, 1, 2500), ("2025-01-02", 2, 2, 5500),
                ("2025-02-01", 1, 1, 9000)], rows
print(f"{len(rows)} mart dates, {sum(row[1] for row in rows)} paid orders, "
      f"{sum(row[3] for row in rows)} revenue cents")
