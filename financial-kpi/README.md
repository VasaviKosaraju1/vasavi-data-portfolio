# Financial KPI dashboard

Explore monthly sales, refunds and gross profit by region for a fictional retailer. The demo includes a filterable HTML dashboard and a CSV at month × region granularity for Power BI.

```mermaid
flowchart LR
    A[Seeded synthetic orders] --> B[SQLite sales table]
    B --> C[Monthly KPI SQL]
    C --> D[Interactive HTML dashboard]
    C --> E[Month-region CSV for Power BI]
```

## Run

Use Python 3.9 or later. Run from this folder. No packages are required.

```bash
python3 dashboard.py
python3 -m unittest -v
```

Open `runtime/dashboard.html` in your browser. A prebuilt seed-42 dashboard is included in [demo](demo/). The demo generates 1,440 synthetic orders, 36 summary rows and $219,532.56 in net revenue.

| KPI | Definition |
|---|---|
| Orders | Count of original order IDs, including refunded orders |
| Gross sales | Original sales amount before refund |
| Refunds | Refund amount, presented as a positive total |
| Net revenue | Gross sales minus refunds |
| Gross profit | Net revenue minus cost. This fixture retains cost on refunded orders |
| Gross margin | Total gross profit divided by total net revenue |

## Power BI Desktop

1. Choose **Get Data → Text/CSV** and import `runtime/monthly_kpis.csv` or `demo/monthly_kpis.csv`. Name the table `monthly_kpis`. Set `month` to Date, `region` to Text, and amounts and counts to Whole Number.
2. Add a Month axis (use the plain date field), a Net Revenue line or column chart, a Region slicer, and cards for Orders, Net Revenue, Refunds, Gross Profit, and Gross Margin.
3. Add these measures individually. Format monetary measures as USD and margin as Percentage.

```dax
Orders = SUM(monthly_kpis[orders])
Gross Sales = DIVIDE(SUM(monthly_kpis[gross_cents]), 100)
Refunds = DIVIDE(SUM(monthly_kpis[refund_cents]), 100)
Net Revenue = DIVIDE(SUM(monthly_kpis[net_cents]), 100)
Gross Profit = DIVIDE(SUM(monthly_kpis[profit_cents]), 100)
Gross Margin = DIVIDE([Gross Profit], [Net Revenue])
```

4. Reconcile the unfiltered totals with the bundled dashboard and compare the East filter to 420 orders and $63,531.71 in net revenue.

The CSV, SQL, and browser interaction were verified locally. The DAX and import steps require verification in Power BI Desktop. [Microsoft Text/CSV connector guide](https://learn.microsoft.com/en-us/power-query/connectors/text-csv)
