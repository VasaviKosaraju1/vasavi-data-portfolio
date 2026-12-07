# Execution evidence

The four projects run on generated synthetic fixtures. The images below capture the running dashboard or a rendered excerpt of recorded local execution results. The sources and expected results are reproducible from the linked project instructions.

| Project | Synthetic input | Verified output |
| --- | --- | --- |
| [Financial lakehouse](../financial-lakehouse/) | 8 JSON Lines records across two immutable files, including a duplicate, refund, revision and 2 rejects | 3 current transactions; daily net amounts of 10,500 and 3,000 cents after correction and replay |
| [Warehouse ELT](../warehouse-elt/) | 5 CSV orders with dates, customer IDs, statuses and amounts in cents | 2 dbt models, 11 passing data tests and 2 successful Airflow tasks; 4 paid orders totaling 17,000 cents |
| [Financial KPI dashboard](../financial-kpi/) | 1,440 generated retail orders with sales, refunds and costs across 3 regions | 36 month-region rows; $219,532.56 net revenue |
| [Customer retention](../customer-retention/) | 2,400 fictional subscribers with tenure, visits, support tickets and a simulated next-month cancellation label | 600 held out; logistic ROC AUC 0.800091 versus constant baseline 0.500000 |

## Financial lakehouse

![Passing Delta integration test and fixture reconciliation](lakehouse.jpg)

## Warehouse ELT

![Airflow, dbt and DuckDB execution results](warehouse.jpg)

## Financial KPI dashboard

![Browser screenshot of the financial KPI dashboard on synthetic retail orders](financial-kpi.jpg)

## Customer retention

![Recorded holdout sizes, classification scores and confusion matrix](churn.jpg)

See [verification details](../VERIFICATION.md) for test scope and the limits of Snowflake, AWS S3 and Power BI verification. [GitHub Actions](https://github.com/VasaviKosaraju1/vasavi-data-portfolio/actions) shows the repository checks.
