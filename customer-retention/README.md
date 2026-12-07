# Subscription churn analysis

Which customers cancel next month in a synthetic subscription business? Compare a logistic regression model with a constant-prevalence baseline, then aggregate held-out outcomes by subscription plan and tenure.

```mermaid
flowchart LR
    A[Seeded customer snapshot] --> B[Stratified train-test split]
    B --> C[Train-only scaling and model fitting]
    B --> D[Untouched held-out customers]
    C --> E[Compare logistic model and baseline]
    D --> E
    E --> F[Scores and evaluation JSON]
    D --> G[SQLite churn by segment CSV]
```

## Run

Use Python 3.9–3.11. From this folder run:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python analyze.py
python -m unittest -v
```

The generator creates 2,400 distinct fictional customers. Plan, tenure, visits and tickets are available at observation time. The label is cancellation in the following month. The simulated cancellation probability uses those four features, so the measured scores reflect recovery of a relationship built into the generator. Each customer appears once. The seeded split holds out 600 people and uses 1,800 for fitting. Standardization is fitted only on the training partition. The threshold is fixed at 0.5 and has no assumed outreach budget or business cost.

| Output | Grain and use |
|---|---|
| `customers.csv` | One generated customer with four features and the next-month label |
| `scored_holdout.csv` | One held-out customer with the observed label, predicted probability, and threshold flag |
| `churn_by_segment.csv` | Held-out customer counts and observed churn by plan and tenure band |
| `evaluation.json` | ROC AUC, average precision, precision, recall, confusion matrices and split sizes |

See [sample outputs](demo/) and [measured results](../VERIFICATION.md). For a dashboard, use plan and tenure as slicers, show customers and churned customers, and calculate the combined rate as total churned divided by total customers. For outreach triage, sort the held-out predictions by score and compare flags with labels. Neither the model evaluation nor the segment rates estimates business impact. Real use would require time-based evaluation on subsequent cohorts.
