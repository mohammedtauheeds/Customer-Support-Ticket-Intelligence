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


# -----------------------------------------
# IDENTIFY CONFLICTING DUPLICATE TEXT
# -----------------------------------------

df["text_key"] = (
    df["subject"].str.lower().str.strip()
    + " "
    + df["body"].str.lower().str.strip()
)

priority_counts = df.groupby("text_key")["priority"].nunique()

conflicting_texts = priority_counts[
    priority_counts > 1
].index

df_clean = df[
    ~df["text_key"].isin(conflicting_texts)
].copy()


print("=" * 65)
print("PRIORITY CONFLICT CLEANING EXPERIMENT")
print("=" * 65)

print("Original dataset:", len(df))
print("Conflicting text groups:", len(conflicting_texts))
print("Tickets removed:", len(df) - len(df_clean))
print("Remaining tickets:", len(df_clean))


# -----------------------------------------
# TRAIN / TEST SPLIT
# -----------------------------------------

X = df_clean["text"]
y = df_clean["priority"]

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)


# -----------------------------------------
# TF-IDF
# -----------------------------------------

vectorizer = TfidfVectorizer(
    max_features=10000,
    ngram_range=(1, 2),
    stop_words="english"
)

X_train_vec = vectorizer.fit_transform(X_train)
X_test_vec = vectorizer.transform(X_test)


# -----------------------------------------
# TRAIN MODEL
# -----------------------------------------

model = LogisticRegression(
    max_iter=1000,
    class_weight="balanced",
    random_state=42
)

model.fit(X_train_vec, y_train)

predictions = model.predict(X_test_vec)


# -----------------------------------------
# EVALUATION
# -----------------------------------------

print("\n" + "=" * 65)
print("CLEANED DATASET MODEL PERFORMANCE")
print("=" * 65)

print("Accuracy:", round(accuracy_score(y_test, predictions), 4))

print("\nClassification Report:")

print(
    classification_report(
        y_test,
        predictions,
        labels=["High", "Medium", "Low"],
        zero_division=0
    )
)