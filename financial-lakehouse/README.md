# Financial transaction lakehouse

Ingest synthetic transaction files in batches and publish daily net transaction value. The fixture exercises a duplicate sale, refunds, a correction, an old revision, and two invalid records.

```mermaid
flowchart LR
    A[Immutable JSON Lines files] --> B[Bronze Delta raw lines]
    A --> C[Validate and rank revisions]
    C --> D[Silver Delta current transactions]
    C --> Q[Delta rejects]
    D --> G[Gold Delta daily net activity]
    G --> L[Processed-file checkpoint]
```

## Run

Use Python 3.9–3.11 and JDK 17. Spark downloads matching Delta jars from Maven Central on first run. Run the commands from this folder.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export SPARK_LOCAL_IP=127.0.0.1
python generate.py --batches 1
python pipeline.py
python generate.py --batches 2
python pipeline.py
python pipeline.py
python -m unittest -v
```

Use a new output path for a clean replay. The first run produces 8,500 net cents. The second corrects the first day to 10,500 and adds a second day with 3,000 net cents. The third sees zero new batches.

| Layer | Grain | Key |
|---|---|---|
| Bronze | One raw line, including duplicates and invalid records | File name and line number |
| Silver | One accepted current transaction | Transaction ID |
| Rejects | One invalid line with its first validation failure | File name and line number |
| Gold | One day with accepted transactions | Event date |

Amounts are positive integer cents in the feed. Gold subtracts refunds. Silver only replaces a transaction when a higher revision arrives. For equal revisions the first accepted version wins, with line order breaking ties within each file. Run with one writer and immutable file names. The atomic file checkpoint advances after all Delta writes. A replay uses the same keys to recover after a partial write. Gold is rebuilt from current Silver after each batch so corrections can move between days. The local demo reads each incoming file into memory and uses a local file checkpoint, so its fixture counts do not establish scale or throughput.

See [Delta/Spark compatibility](https://docs.delta.io/releases/).
