import csv
import tempfile
import unittest
from pathlib import Path

from analyze import build


class ChurnTest(unittest.TestCase):
    def test_reproducibility_and_segment_reconciliation(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder)
            report = build(output)
            first = (output / "scored_holdout.csv").read_bytes()
            self.assertEqual(report, build(output))
            self.assertEqual(first, (output / "scored_holdout.csv").read_bytes())
            self.assertEqual(report["training_size"], 1800)
            self.assertEqual(report["test_size"], 600)
            self.assertEqual(report["baseline"]["roc_auc"], .5)
            model = report["logistic_regression"]
            self.assertGreater(model["average_precision"], report["baseline"]["average_precision"])
            with (output / "scored_holdout.csv").open() as handle:
                scored = list(csv.DictReader(handle))
            with (output / "churn_by_segment.csv").open() as handle:
                segments = list(csv.DictReader(handle))
            self.assertEqual(len({row["customer_id"] for row in scored}), 600)
            self.assertEqual(sum(int(row["customers"]) for row in segments), 600)
            self.assertEqual(sum(int(row["churned_customers"]) for row in segments),
                             sum(int(row["churned"]) for row in scored))
            matrix = model["confusion_matrix"]
            self.assertEqual(sum(matrix.values()), 600)
            self.assertEqual(matrix["tp"] + matrix["fp"], sum(int(row["flagged"]) for row in scored))
