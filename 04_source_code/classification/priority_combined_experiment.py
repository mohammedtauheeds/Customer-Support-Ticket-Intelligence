import pandas as pd
from pathlib import Path
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

# -----------------------------------------
# PATHS
# -----------------------------------------

BASE_DIR = Path(__file__).resolve().parents[2]
INPUT_FILE = BASE_DIR / "02_evaluation" / "priority_rules_evaluation.csv"

df = pd.read_csv(INPUT_FILE)

df["category"] = df["category"].astype(str).str.strip()
df["priority"] = df["priority"].astype(str).str.strip().str.title()
df["rule_prediction"] = df["rule_prediction"].astype(str).str.strip().str.title()

# -----------------------------------------
# CATEGORY PRIORITY MAP
# -----------------------------------------

category_map = df.groupby("category")["priority"].agg(lambda x: x.mode()[0])

df["category_prediction"] = df["category"].map(category_map)

# -----------------------------------------
# COMBINATION EXPERIMENT
# -----------------------------------------

def combine_predictions(row):
    category_pred = row["category_prediction"]
    rule_pred = row["rule_prediction"]
    score = row["rule_score"]

    # Strong rule signals override category baseline
    if score >= 5:
        return "High"

    # If rules detect some issue, use Medium
    if score >= 1:
        return "Medium"

    # Otherwise fall back to category baseline
    return category_pred

df["combined_prediction"] = df.apply(combine_predictions, axis=1)

# -----------------------------------------
# EVALUATION
# -----------------------------------------

print("=" * 65)
print("CATEGORY + RULE COMBINED EXPERIMENT")
print("=" * 65)

print("\nAccuracy:")
print(round(accuracy_score(df["priority"], df["combined_prediction"]), 4))

print("\nClassification Report:")
print(classification_report(df["priority"], df["combined_prediction"]))

print("\nConfusion Matrix (High, Medium, Low):")
print(confusion_matrix(
    df["priority"],
    df["combined_prediction"],
    labels=["High", "Medium", "Low"]
))

# -----------------------------------------
# COMPARISON
# -----------------------------------------

print("\n--- MODEL COMPARISON ---")

for name, column in [
    ("Category Baseline", "category_prediction"),
    ("Rule-Based", "rule_prediction"),
    ("Combined", "combined_prediction")
]:
    print(f"\n{name}")
    print("Accuracy:", round(accuracy_score(df["priority"], df[column]), 4))
    print(classification_report(df["priority"], df[column]))