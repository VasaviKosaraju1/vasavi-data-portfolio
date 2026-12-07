"""Upload deterministic synthetic orders to a local S3-compatible endpoint."""
import csv
import io
import os

import boto3


def client():
    return boto3.client(
        "s3", endpoint_url=os.environ.get("S3_ENDPOINT", "http://127.0.0.1:5000"),
        region_name="us-east-1", aws_access_key_id="local-demo",
        aws_secret_access_key="local-demo",
    )


BUCKET = "portfolio-warehouse"
KEY = "inputs/orders.csv"


def upload():
    s3 = client()
    buckets = s3.list_buckets()["Buckets"]
    if not any(bucket["Name"] == BUCKET for bucket in buckets):
        s3.create_bucket(Bucket=BUCKET)
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["order_id", "order_date", "customer_id", "status", "amount_cents"])
    writer.writerows([
        (1, "2025-01-01", "c1", "paid", 2500),
        (2, "2025-01-01", "c2", "canceled", 6000),
        (3, "2025-01-02", "c1", "paid", 4000),
        (4, "2025-01-02", "c3", "paid", 1500),
        (5, "2025-02-01", "c2", "paid", 9000),
    ])
    s3.put_object(Bucket=BUCKET, Key=KEY, Body=buffer.getvalue().encode("utf-8"))
    print(f"Uploaded 5 synthetic orders to s3://{BUCKET}/{KEY}")


if __name__ == "__main__":
    upload()
