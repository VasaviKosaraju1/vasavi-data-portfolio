# Vasavi Kosaraju | Data Engineering & Analytics Portfolio

Four reproducible projects using synthetic transactions, orders, and subscriptions. Each directory has its own setup, architecture, demo, and tests.

| Project | What it demonstrates | Stack |
|---|---|---|
| [Financial lakehouse](financial-lakehouse/) | Incremental ingestion, data quality, revision-aware merges, and replay recovery | Python, PySpark, Delta Lake |
| [Warehouse ELT](warehouse-elt/) | S3 snapshot loading, SQL models, reconciliation tests, and orchestration | boto3, DuckDB, dbt, Airflow, Snowflake SQL |
| [Financial KPI dashboard](financial-kpi/) | SQL metric definitions, an interactive browser dashboard, and a Power BI build guide | SQLite, Python, HTML, DAX |
| [Customer retention](customer-retention/) | Holdout evaluation, baseline comparison, and segment reporting | Python, scikit-learn, SQLite |

Start with the lakehouse and warehouse for Data Engineer applications. Start with the financial dashboard and retention analysis for Data Analyst applications. All reported counts and model scores come from the included synthetic fixtures. See [verification](VERIFICATION.md) for executed checks and [publishing](PUBLISH.md) to put the repository on GitHub.

Licensed under [MIT](LICENSE).

## Screenshots and test results

See [execution evidence](evidence/) for screenshots and measured results from all four projects. The evidence identifies each synthetic dataset and links to its setup and architecture.

[GitHub Actions](https://github.com/VasaviKosaraju1/vasavi-data-portfolio/actions) runs the Spark and Delta integration test, the S3 and Airflow warehouse build with dbt tests, and the two analytics test suites. After these checks pass on main, the workflow publishes a tested source ZIP as a downloadable build artifact.
