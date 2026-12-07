# Local verification

Executed on macOS with Python 3.9.6. The Spark test used JDK 17, PySpark 3.5.5 and Delta Lake 3.3.0. All inputs are generated synthetic fixtures.

| Project | Executed check | Result |
|---|---|---|
| Financial lakehouse | Delta integration test covering initial load, incremental corrections, an unchanged rerun and replay after a simulated checkpoint failure | Passed. 8 input lines, 3 current transactions, 2 quarantined rows. Gold net activity was 10,500 and 3,000 cents across two days |
| Warehouse ELT | Local Moto S3 API, DuckDB loader, dbt build, Airflow DAG test, and mart reconciliation | Passed. 5 raw orders, 2 dbt models, 11 passing dbt data tests, 2 successful Airflow tasks, 4 paid orders totaling 17,000 cents |
| Financial KPI | SQL-to-order reconciliation and reproducible export test, plus interactive browser filter | Passed. 1,440 synthetic orders and 36 month-region rows. All-region net revenue was $219,532.56. East showed 420 orders and $63,531.71 |
| Customer retention | Repeated holdout evaluation and segment reconciliation test | Passed. 600 held-out customers with 176 cancellations. Logistic ROC AUC 0.800091 and average precision 0.651414, versus baseline 0.500000 and 0.293333 |

At the fixed 0.5 threshold, logistic regression flagged 131 held-out customers, including 84 true positives and 47 false positives. Precision was 0.641221 and recall was 0.477273. The full confusion matrix is available in [evaluation.json](customer-retention/demo/evaluation.json).

The Delta integration test took 30.377 seconds including session startup on this machine. dbt reported 0.79 seconds for its two models and 11 tests during the Airflow run. These are observed tiny-fixture test durations, with no throughput or production baseline.

Live Snowflake, AWS S3, Power BI Desktop and Power BI Service are unverified. The browser verification used the included HTML dashboard. GitHub Actions is configured for Ubuntu and Python 3.11.

The Snowflake adapter also passed local `dbt parse` with placeholder connection settings.
