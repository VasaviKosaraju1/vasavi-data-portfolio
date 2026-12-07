"""Generate two synthetic batches with a correction, duplicate, and rejects."""
import argparse
import json
from pathlib import Path


def generate(output, batches=2):
    output.mkdir(parents=True, exist_ok=True)
    sale = dict(transaction_id="t1", event_date="2025-01-01", amount_cents=10000,
                operation="sale", revision=1)
    refund = dict(transaction_id="t2", event_date="2025-01-01", amount_cents=1500,
                  operation="refund", revision=1)
    records = [
        [sale, sale, refund, {**sale, "transaction_id": "bad", "amount_cents": -100}],
        [{**sale, "amount_cents": 12000, "revision": 2}, sale,
         {**sale, "transaction_id": "t3", "event_date": "2025-01-02", "amount_cents": 3000},
         {**sale, "transaction_id": "bad-date", "event_date": "2025-02-30"}],
    ]
    for index, batch in enumerate(records[:batches], 1):
        (output / f"batch_{index:02d}.jsonl").write_text(
            "".join(json.dumps(record) + "\n" for record in batch)
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--batches", type=int, choices=(1, 2), default=2)
    parser.add_argument("--output", type=Path, default=Path("runtime/incoming"))
    args = parser.parse_args()
    generate(args.output, args.batches)
