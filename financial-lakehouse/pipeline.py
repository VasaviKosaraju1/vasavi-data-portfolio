"""Incrementally ingest immutable, ordered JSON Lines batches into Delta."""
import argparse
import json
from pathlib import Path

from delta import DeltaTable, configure_spark_with_delta_pip
from pyspark.sql import SparkSession, Window, functions as F
from pyspark.sql.types import (
    LongType, StringType, StructField, StructType,
)

SCHEMA = StructType([
    StructField("transaction_id", StringType()),
    StructField("event_date", StringType()),
    StructField("amount_cents", LongType()),
    StructField("operation", StringType()),
    StructField("revision", LongType()),
])


def session():
    return configure_spark_with_delta_pip(
        SparkSession.builder.master("local[2]").appName("financial-lakehouse")
        .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
        .config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog")
        .config("spark.sql.shuffle.partitions", "2")
        .config("spark.databricks.delta.snapshotPartitions", "2")
        .config("spark.sql.session.timeZone", "UTC")
        .config("spark.ui.enabled", "false")
    ).getOrCreate()


def merge(spark, data, path, condition, newer=None, replace=False):
    if DeltaTable.isDeltaTable(spark, path):
        statement = DeltaTable.forPath(spark, path).alias("t").merge(data.alias("s"), condition)
        if replace:
            statement = statement.whenMatchedUpdateAll(condition=newer)
        statement.whenNotMatchedInsertAll().execute()
    else:
        data.write.format("delta").save(path)


def run(spark, incoming, root):
    root = root.resolve()
    root.mkdir(parents=True, exist_ok=True)
    bronze, silver, gold, rejected = (str(root / layer) for layer in
                                      ("bronze", "silver", "gold", "rejected"))
    ledger = root / "processed.json"
    processed = set(json.loads(ledger.read_text())) if ledger.exists() else set()
    files = [file for file in sorted(incoming.glob("*.jsonl")) if file.name not in processed]
    for file in files:
        rows = [(file.name, number, value) for number, value in
                enumerate(file.read_text().splitlines(), 1)]
        raw = spark.createDataFrame(rows, "batch string, line long, raw string")
        merge(spark, raw, bronze, "t.batch = s.batch AND t.line = s.line")
        parsed = (raw.withColumn("record", F.from_json("raw", SCHEMA))
                  .select("*", "record.*").drop("record")
                  .withColumn("date", F.expr("try_cast(event_date as date)")))
        reason = (
            F.when(F.col("transaction_id").isNull() | (F.trim("transaction_id") == ""), "missing_id")
            .when(F.col("date").isNull(), "invalid_date")
            .when(F.col("revision").isNull() | (F.col("revision") < 1), "invalid_revision")
            .when(F.col("amount_cents").isNull() | (F.col("amount_cents") <= 0), "invalid_amount")
            .when(F.col("operation").isNull() | ~F.col("operation").isin("sale", "refund"),
                  "invalid_operation")
        )
        checked = parsed.withColumn("reason", reason)
        merge(spark, checked.where("reason IS NOT NULL").select("batch", "line", "raw", "reason"),
              rejected, "t.batch = s.batch AND t.line = s.line")
        latest = Window.partitionBy("transaction_id").orderBy(F.desc("revision"), F.asc("line"))
        clean = (checked.where("reason IS NULL")
                 .withColumn("rank", F.row_number().over(latest)).where("rank = 1")
                 .select("transaction_id", "date", "operation", "amount_cents", "revision"))
        merge(spark, clean, silver, "t.transaction_id = s.transaction_id",
              "s.revision > t.revision", replace=True)
        (spark.read.format("delta").load(silver).groupBy("date")
         .agg(F.count("*").alias("transactions"),
              F.sum(F.when(F.col("operation") == "sale", F.col("amount_cents"))
                    .otherwise(-F.col("amount_cents"))).alias("net_cents"))
         .write.format("delta").mode("overwrite").save(gold))
        processed.add(file.name)
        temporary = ledger.with_suffix(".tmp")
        temporary.write_text(json.dumps(sorted(processed)))
        temporary.replace(ledger)
    return len(files)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--incoming", type=Path, default=Path("runtime/incoming"))
    parser.add_argument("--output", type=Path, default=Path("runtime/lake"))
    args = parser.parse_args()
    spark = session()
    try:
        print(f"Processed {run(spark, args.incoming, args.output)} new batch(es)")
        gold = args.output.resolve() / "gold"
        if gold.exists():
            spark.read.format("delta").load(str(gold)).orderBy("date").show()
    finally:
        spark.stop()
