import tempfile
import unittest
from pathlib import Path

from generate import generate
from pipeline import run, session


class PipelineTest(unittest.TestCase):
    def test_incremental_correction_and_recovery(self):
        spark = session()
        spark.sparkContext.setLogLevel("ERROR")
        try:
            with tempfile.TemporaryDirectory() as folder:
                incoming, lake = Path(folder) / "incoming", Path(folder) / "lake"

                def read(layer):
                    return spark.read.format("delta").load(str(lake / layer))

                generate(incoming, 1)
                self.assertEqual(run(spark, incoming, lake), 1)
                self.assertEqual(read("gold").first().net_cents, 8500)

                generate(incoming)
                self.assertEqual(run(spark, incoming, lake), 1)
                self.assertEqual(run(spark, incoming, lake), 0)
                # Simulate a failure after Delta writes and before the checkpoint.
                (lake / "processed.json").write_text('["batch_01.jsonl"]')
                self.assertEqual(run(spark, incoming, lake), 1)
                self.assertEqual(read("bronze").count(), 8)
                self.assertEqual(read("silver").count(), 3)
                self.assertEqual(read("rejected").count(), 2)
                self.assertEqual(
                    [(row.transactions, row.net_cents) for row in read("gold").orderBy("date").collect()],
                    [(2, 10500), (1, 3000)],
                )
        finally:
            spark.stop()


if __name__ == "__main__":
    unittest.main()
