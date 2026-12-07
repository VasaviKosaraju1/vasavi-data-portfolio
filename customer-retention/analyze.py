"""Build customer churn features, score a held-out group, and export results."""
import argparse
import csv
import json
import random
import sqlite3
from math import exp
from pathlib import Path

import numpy as np
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score, confusion_matrix, precision_score, recall_score, roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parent
THRESHOLD = 0.5


def generate(seed, size):
    rng = random.Random(seed)
    for customer in range(1, size + 1):
        plan = rng.choice(["monthly", "annual"])
        tenure = rng.randint(1, 36)
        visits = rng.randint(0, 22)
        tickets = rng.randint(0, 5)
        # Draw next-month cancellation from a known relationship plus random noise.
        log_odds = -0.8 + 1.1 * (plan == "monthly") - .055 * tenure - .085 * visits + .42 * tickets
        churned = int(rng.random() < 1 / (1 + exp(-log_odds)))
        yield {"customer_id": f"C{customer:05}", "plan": plan, "tenure_months": tenure,
               "visits_30d": visits, "tickets_30d": tickets, "churned": churned}


def export(output, name, rows):
    with (output / f"{name}.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def evaluate(labels, probabilities):
    predictions = probabilities >= THRESHOLD
    tn, fp, fn, tp = confusion_matrix(labels, predictions, labels=[0, 1]).ravel()
    return {
        "roc_auc": round(roc_auc_score(labels, probabilities), 6),
        "average_precision": round(average_precision_score(labels, probabilities), 6),
        "precision_at_0_5": round(precision_score(labels, predictions, zero_division=0), 6),
        "recall_at_0_5": round(recall_score(labels, predictions, zero_division=0), 6),
        "confusion_matrix": {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)},
    }


def build(output, seed=42):
    output.mkdir(parents=True, exist_ok=True)
    customers = list(generate(seed, 2400))
    features = np.array([[row["plan"] == "monthly", row["tenure_months"], row["visits_30d"],
                          row["tickets_30d"]] for row in customers])
    labels = np.array([row["churned"] for row in customers])
    train, test = train_test_split(np.arange(len(labels)), test_size=.25, random_state=seed,
                                   stratify=labels)
    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=500))
    baseline = DummyClassifier(strategy="prior")
    report = {"seed": seed, "training_size": len(train), "test_size": len(test),
              "threshold": THRESHOLD, "test_prevalence": round(float(labels[test].mean()), 6)}
    for name, classifier in (("baseline", baseline), ("logistic_regression", model)):
        classifier.fit(features[train], labels[train])
        probabilities = classifier.predict_proba(features[test])[:, 1]
        report[name] = evaluate(labels[test], probabilities)

    scored = []
    for index, score in sorted(zip(test, probabilities), key=lambda item: item[0]):
        row = customers[index]
        scored.append({**row, "tenure_band": "01–12" if row["tenure_months"] <= 12 else
                       "13–24" if row["tenure_months"] <= 24 else "25–36",
                       "churn_probability": round(float(score), 8),
                       "flagged": int(score >= THRESHOLD)})

    with sqlite3.connect(":memory:") as connection:
        connection.execute("create table held_out (plan text, tenure_band text, churned integer)")
        connection.executemany("insert into held_out values (?, ?, ?)",
                               [(r["plan"], r["tenure_band"], r["churned"]) for r in scored])
        connection.row_factory = sqlite3.Row
        segments = [dict(row) for row in connection.execute((ROOT / "segments.sql").read_text())]

    export(output, "customers", customers)
    export(output, "scored_holdout", scored)
    export(output, "churn_by_segment", segments)
    (output / "evaluation.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("runtime"))
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    build(args.output, args.seed)
