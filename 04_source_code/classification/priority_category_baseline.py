import pandas as pd
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from pathlib import Path

# -----------------------------------------
# PATHS
# -----------------------------------------

BASE_DIR = Path(__file__).resolve().parents[2]

INPUT_FILE = BASE_DIR / "02_evaluation" / "priority_rules_evaluation.csv"


# -----------------------------------------
# LOAD DATA
# -----------------------------------------

df = pd.read_csv(INPUT_FILE)

df["category"] = df["category"].astype(str).str.strip()
df["priority"] = df["priority"].astype(str).str.strip().str.title()

# -----------------------------------------
# CATEGORY-BASED PRIORITY BASELINE
# -----------------------------------------

# Predict the most common priority for each category
category_priority_map = (
    df.groupby("category")["priority"]
    .agg(lambda x: x.mode()[0])
)

df["category_prediction"] = df["category"].map(category_priority_map)

# -----------------------------------------
# EVALUATION
# -----------------------------------------

print("=" * 60)
print("CATEGORY-BASED PRIORITY BASELINE")
print("=" * 60)

print("\nCategory -> Predicted Priority:")
print(category_priority_map.to_string())

print("\nAccuracy:")
print(round(accuracy_score(df["priority"], df["category_prediction"]), 4))

print("\nClassification Report:")
print(classification_report(df["priority"], df["category_prediction"]))

print("\nConfusion Matrix:")
print(confusion_matrix(
    df["priority"],
    df["category_prediction"],
    labels=["High", "Medium", "Low"]
))