# ============================================================
# PRIORITY RULES - MISSED HIGH PRIORITY ANALYSIS
# ============================================================

import os
import sys
import pandas as pd

# Project paths
PROJECT_ROOT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..")
)

DATA_FILE = os.path.join(
    PROJECT_ROOT,
    "01_initial_data",
    "cleaned ticket24-25.csv"
)

SOURCE_DIR = os.path.join(PROJECT_ROOT, "04_source_code")
sys.path.insert(0, SOURCE_DIR)

from classification.priority_rules import detect_priority_signals


# Load dataset
df = pd.read_csv(DATA_FILE)

# Clean dataset
df = df.dropna(subset=["priority"]).copy()
df = df[df["category"] != "No category provided"].copy()

df["priority"] = df["priority"].astype(str).str.strip().str.title()
df["subject"] = df["subject"].fillna("")
df["body"] = df["body"].fillna("")

# Apply rules
predictions = []

for _, row in df.iterrows():
    result = detect_priority_signals(
        str(row["subject"]),
        str(row["body"])
    )
    predictions.append(result["suggested_priority"])

df["rule_prediction"] = predictions

# ------------------------------------------------------------
# FIND MISSED HIGH PRIORITY TICKETS
# ------------------------------------------------------------

missed_high = df[
    (df["priority"] == "High") &
    (df["rule_prediction"] != "High")
]

print("=" * 70)
print("MISSED HIGH-PRIORITY TICKETS ANALYSIS")
print("=" * 70)

print(f"\nActual High Priority Tickets: {(df['priority'] == 'High').sum()}")
print(f"Missed High Tickets: {len(missed_high)}")

print("\n" + "=" * 70)
print("CATEGORY DISTRIBUTION OF MISSED HIGH TICKETS")
print("=" * 70)

print(missed_high["category"].value_counts())

print("\n" + "=" * 70)
print("MOST COMMON WORDS IN MISSED HIGH TICKET SUBJECTS")
print("=" * 70)

print(missed_high["subject"].value_counts().head(30))

print("\n" + "=" * 70)
print("SAMPLE MISSED HIGH-PRIORITY TICKETS")
print("=" * 70)

for _, row in missed_high.head(30).iterrows():

    print("\n----------------------------------------")
    print("Category:", row["category"])
    print("Subject:", row["subject"])
    print("Body:", str(row["body"])[:300])
    print("Actual Priority:", row["priority"])
    print("Rule Prediction:", row["rule_prediction"])

# ------------------------------------------------------------
# SAVE MISSED TICKETS
# ------------------------------------------------------------

output_file = os.path.join(
    PROJECT_ROOT,
    "02_evaluation",
    "missed_high_priority_tickets.csv"
)

missed_high.to_csv(output_file, index=False)

print("\n" + "=" * 70)
print("MISSED TICKETS SAVED")
print("=" * 70)
print(output_file)