import csv
import tempfile
import unittest
from pathlib import Path

from dashboard import build


class DashboardTest(unittest.TestCase):
    def test_export_reconciles_to_orders_and_repeats(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder)
            rows = build(output)
            self.assertEqual(rows, build(output))
            self.assertEqual(len(rows), 36)
            self.assertEqual(len({(r["month"], r["region"]) for r in rows}), 36)
            self.assertEqual(sum(r["orders"] for r in rows), 1440)
            with (output / "orders.csv").open() as handle:
                orders = list(csv.DictReader(handle))
            for field in ("gross_cents", "refund_cents", "cost_cents"):
                self.assertEqual(sum(r[field] for r in rows), sum(int(r[field]) for r in orders))
            for row in rows:
                self.assertEqual(row["net_cents"], row["gross_cents"] - row["refund_cents"])
                self.assertEqual(row["profit_cents"], row["net_cents"] - row["cost_cents"])
            self.assertNotIn("__KPI_DATA__", (output / "dashboard.html").read_text())
