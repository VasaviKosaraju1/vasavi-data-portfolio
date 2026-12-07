# S3-to-warehouse ELT

Load a synthetic order snapshot into a raw schema. Use dbt SQL to type, validate and aggregate paid orders into a daily sales mart.

```mermaid
flowchart LR
    A[Synthetic orders] --> B[Local S3 API via Moto]
    B --> C[Raw DuckDB snapshot]
    C --> D[dbt staging model]
    D --> E[dbt daily sales mart]
    F[Airflow] -. Orchestrates .-> C
    F -. Orchestrates .-> D
```

## Run on your machine

Use Python 3.9–3.11. From this folder, create the environment and start the local S3 emulator.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
moto_server -H 127.0.0.1 -p 5000
```

In another terminal, run from the same folder.

```bash
source .venv/bin/activate
python generate.py
python load.py
dbt build --profiles-dir . --target local
python check_demo.py
```

The fixture loads five raw orders. See the [sample mart](demo/fct_daily_sales.csv). Three dates contain four paid orders totaling 17,000 cents. The two dbt models run 11 tests, including unique keys, status validation, and raw-to-mart reconciliation. Rerunning replaces the same raw snapshot and recreates the marts. The sample loader expects one input CSV at the key in `generate.py`. To use a different local S3 endpoint, set `S3_ENDPOINT` in both terminals.

## Run through Airflow

Keep Moto running and upload the fixture first. Use a separate Python 3.11 environment for Airflow. Airflow calls the dbt environment through its absolute path and serializes DAG runs.

```bash
deactivate
python3.11 -m venv .venv-airflow
source .venv-airflow/bin/activate
pip install apache-airflow==2.10.5 \
  --constraint https://raw.githubusercontent.com/apache/airflow/constraints-2.10.5/constraints-3.11.txt
export AIRFLOW_HOME="$PWD/runtime/airflow"
export AIRFLOW__CORE__DAGS_FOLDER="$PWD/dags"
export AIRFLOW__CORE__LOAD_EXAMPLES=False
export WAREHOUSE_VENV="$PWD/.venv"
airflow db migrate
airflow dags test orders_warehouse 2025-01-03
"$WAREHOUSE_VENV/bin/python" check_demo.py
```

## Snowflake deployment path

The model SQL uses constructs shared by DuckDB and Snowflake. Run the cloud path in a separate environment with `requirements-snowflake.txt`. Create a database and warehouse, then provide `SNOWFLAKE_ACCOUNT`, `SNOWFLAKE_USER`, `SNOWFLAKE_PASSWORD`, `SNOWFLAKE_ROLE`, `SNOWFLAKE_DATABASE`, and `SNOWFLAKE_WAREHOUSE` through environment variables. Use a role with the needed warehouse, schema, stage, and table access in a development database.

With the synthetic fixture uploaded to Moto, create `runtime/` and download the local object.

```bash
mkdir -p runtime
python -c 'from generate import BUCKET, KEY, client; client().download_file(BUCKET, KEY, "runtime/orders.csv")'
```

From this folder run [the staging and COPY script](snowflake/load.sql) in a Snowflake CLI session using the target database, warehouse, and role, then run `dbt build --profiles-dir . --target snowflake`. The SQL file loads a temporary snapshot before publishing the raw table. The included Airflow DAG runs the local adapter. This cloud route has no live Snowflake or AWS verification.

See [dbt adapter setup](https://docs.getdbt.com/docs/local/connect-data-platform/duckdb-setup) and [Airflow installation](https://airflow.apache.org/docs/apache-airflow/2.10.5/installation/installing-from-pypi.html).
