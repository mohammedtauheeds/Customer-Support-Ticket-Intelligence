import pandas as pd
from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report

# -----------------------------------------
# PATHS
# -----------------------------------------

BASE_DIR = Path(__file__).resolve().parents[2]
INPUT_FILE = BASE_DIR / "01_initial_data" / "cleaned ticket24-25.csv"

# -----------------------------------------
# LOAD DATA
# -----------------------------------------

df = pd.read_csv(INPUT_FILE)

df = df.dropna(subset=["priority", "category"]).copy()

df["priority"] = df["priority"].astype(str).str.strip().str.title()
df["category"] = df["category"].astype(str).str.strip()

df = df[
    df["priority"].isin(["High", "Medium", "Low"])
    & (df["category"] != "No category provided")
].copy()

df["subject"] = df["subject"].fillna("").astype(str)
df["body"] = df["body"].fillna("").astype(str)

df["text"] = df["subject"] + " " + df["body"]

X = df["text"]
y = df["priority"]
category = df["category"]

# -----------------------------------------
# SAME TRAIN / TEST SPLIT
# -----------------------------------------

X_train, X_test, y_train, y_test, cat_train, cat_test = train_test_split(
    X,
    y,
    category,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# -----------------------------------------
# MODEL 1: TF-IDF + LOGISTIC REGRESSION
# -----------------------------------------

vectorizer = TfidfVectorizer(
    max_features=10000,
    ngram_range=(1, 2),
    stop_words="english"
)

X_train_vec = vectorizer.fit_transform(X_train)
X_test_vec = vectorizer.transform(X_test)

ml_model = LogisticRegression(
    max_iter=1000,
    class_weight="balanced",
    random_state=42
)

ml_model.fit(X_train_vec, y_train)
ml_predictions = ml_model.predict(X_test_vec)

# -----------------------------------------
# MODEL 2: CATEGORY BASELINE
# -----------------------------------------

category_priority_map = (
    pd.DataFrame({"category": cat_train, "priority": y_train})
    .groupby("category")["priority"]
    .agg(lambda x: x.mode()[0])
)

category_predictions = cat_test.map(category_priority_map)

# Fallback for categories not seen in training
fallback_priority = y_train.mode()[0]
category_predictions = category_predictions.fillna(fallback_priority)

# -----------------------------------------
# EVALUATION
# -----------------------------------------

print("=" * 65)
print("FAIR PRIORITY MODEL COMPARISON")
print("=" * 65)

for name, predictions in [
    ("TF-IDF + Logistic Regression", ml_predictions),
    ("Category Baseline", category_predictions)
]:
    print(f"\n{'-' * 65}")
    print(name)
    print("-" * 65)

    print("Accuracy:", round(accuracy_score(y_test, predictions), 4))

    print("\nClassification Report:")
    print(classification_report(
        y_test,
        predictions,
        labels=["High", "Medium", "Low"],
        zero_division=0
    ))
# -----------------------------------------
# SAVE ML PREDICTIONS FOR ERROR ANALYSIS
# -----------------------------------------

results = df.loc[X_test.index, [
    "ticket_id",
    "category",
    "subject",
    "body",
    "priority"
]].copy()

results["prediction"] = ml_predictions

OUTPUT_FILE = BASE_DIR / "02_evaluation" / "ml_priority_predictions.csv"
results.to_csv(OUTPUT_FILE, index=False)

print("\nPredictions saved to:", OUTPUT_FILE)
print("Total test tickets:", len(results))