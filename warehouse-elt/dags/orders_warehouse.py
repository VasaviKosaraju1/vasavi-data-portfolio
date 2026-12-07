"""Run the warehouse snapshot and dbt build sequentially in Airflow 2.10."""
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from airflow.decorators import dag, task

ROOT = Path(__file__).resolve().parents[1]


def project_command(*parts):
    bin_dir = Path(os.environ["WAREHOUSE_VENV"]) / "bin"
    subprocess.run([str(bin_dir / parts[0]), *parts[1:]], cwd=ROOT, check=True)


@dag(dag_id="orders_warehouse", start_date=datetime(2025, 1, 1, tzinfo=timezone.utc),
     schedule=None, catchup=False, max_active_runs=1, tags=["portfolio"])
def orders_warehouse():
    @task(retries=1)
    def load_snapshot():
        project_command("python", "load.py")

    @task(retries=1)
    def build_and_test():
        project_command("dbt", "build", "--profiles-dir", ".", "--target", "local")

    load_snapshot() >> build_and_test()


orders_warehouse()
