# ============================================================
# PRIORITY RULES - REAL DATASET EVALUATION
# ============================================================

import os
import sys
import pandas as pd
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

# Add project source directory to Python path
PROJECT_ROOT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..")
)

SOURCE_DIR = os.path.join(PROJECT_ROOT, "04_source_code")
DATA_FILE = os.path.join(
    PROJECT_ROOT,
    "01_initial_data",
    "cleaned ticket24-25.csv"
)

sys.path.insert(0, SOURCE_DIR)

from classification.priority_rules import detect_priority_signals


print("=" * 70)
print("PRIORITY RULES - REAL DATASET EVALUATION")
print("=" * 70)

# ------------------------------------------------------------
# 1. Load dataset
# ------------------------------------------------------------

df = pd.read_csv(DATA_FILE)

print(f"\nTotal tickets loaded: {len(df)}")

# Remove missing priorities
df = df.dropna(subset=["priority"]).copy()

# Remove unknown category tickets
df = df[df["category"] != "No category provided"].copy()

# Normalize priority labels
df["priority"] = df["priority"].astype(str).str.strip().str.title()

# ------------------------------------------------------------
# 2. Apply priority rules
# ------------------------------------------------------------

predictions = []
scores = []
signals_list = []

print("\nApplying priority rules to tickets...")

for _, row in df.iterrows():

    subject = str(row.get("subject", ""))
    body = str(row.get("body", ""))

    result = detect_priority_signals(subject, body)

    predictions.append(result["suggested_priority"])
    scores.append(result["severity_score"])
    signals_list.append(", ".join(result["signals"]))

df["rule_prediction"] = predictions
df["rule_score"] = scores
df["rule_signals"] = signals_list

print("Rule processing completed!")

# ------------------------------------------------------------
# 3. Compare predictions with original labels
# ------------------------------------------------------------

y_true = df["priority"]
y_pred = df["rule_prediction"]

accuracy = accuracy_score(y_true, y_pred)

print("\n" + "=" * 70)
print("EVALUATION RESULTS")
print("=" * 70)

print(f"\nDataset tickets evaluated: {len(df)}")
print(f"Rule-based accuracy: {accuracy * 100:.2f}%")

print("\nClassification Report:")
print(classification_report(y_true, y_pred, zero_division=0))

print("\nConfusion Matrix:")
print(confusion_matrix(
    y_true,
    y_pred,
    labels=["High", "Medium", "Low"]
))

# ------------------------------------------------------------
# 4. High Priority Recall
# ------------------------------------------------------------

high_actual = (y_true == "High")
high_predicted = (y_pred == "High")

high_correct = (high_actual & high_predicted).sum()
high_total = high_actual.sum()

high_recall = high_correct / high_total if high_total > 0 else 0

print("\n" + "=" * 70)
print("HIGH PRIORITY PERFORMANCE")
print("=" * 70)

print(f"Actual High tickets: {high_total}")
print(f"Correctly detected High: {high_correct}")
print(f"High Priority Recall: {high_recall * 100:.2f}%")

# ------------------------------------------------------------
# 5. Show sample predictions
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("SAMPLE TICKET COMPARISON")
print("=" * 70)

sample = df.sample(min(15, len(df)), random_state=42)

for _, row in sample.iterrows():

    print("\n----------------------------------------")
    print(f"Subject: {row['subject']}")
    print(f"Actual Priority: {row['priority']}")
    print(f"Rule Prediction: {row['rule_prediction']}")
    print(f"Score: {row['rule_score']}")
    print(f"Signals: {row['rule_signals']}")

# ------------------------------------------------------------
# 6. Save evaluation results
# ------------------------------------------------------------

output_file = os.path.join(
    PROJECT_ROOT,
    "02_evaluation",
    "priority_rules_evaluation.csv"
)

df.to_csv(output_file, index=False)

print("\n" + "=" * 70)
print("EVALUATION FILE SAVED")
print("=" * 70)
print(output_file)