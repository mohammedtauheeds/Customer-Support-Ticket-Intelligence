# ============================================================
# PRIORITY CLASSIFICATION EXPERIMENT
# Train on dataset excluding conflicting priority labels
# ============================================================

import pandas as pd
import re

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

# ------------------------------------------------------------
# 1. LOAD DATA
# ------------------------------------------------------------

DATA_PATH = "01_initial_data/cleaned ticket24-25.csv"

df = pd.read_csv(DATA_PATH)

# Remove rows with missing priorities
df = df.dropna(subset=["priority"]).copy()

# Normalize priority labels
df["priority"] = df["priority"].astype(str).str.strip().str.title()

# Fill missing text
df["subject"] = df["subject"].fillna("")
df["body"] = df["body"].fillna("")

# ------------------------------------------------------------
# 2. NORMALIZE TICKET BODY
# ------------------------------------------------------------

def normalize_body(text):
    text = str(text).lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()

df["normalized_body"] = df["body"].apply(normalize_body)

# ------------------------------------------------------------
# 3. FIND CONFLICTING PRIORITY LABELS
# ------------------------------------------------------------

priority_counts = df.groupby("normalized_body")["priority"].nunique()

conflicting_bodies = priority_counts[priority_counts > 1].index

print("Conflicting ticket bodies:", len(conflicting_bodies))

# ------------------------------------------------------------
# 4. REMOVE CONFLICTING TICKET BODIES
# ------------------------------------------------------------

clean_df = df[
    ~df["normalized_body"].isin(conflicting_bodies)
].copy()

print("\nOriginal dataset:", len(df))
print("Clean experimental dataset:", len(clean_df))
print("Removed rows:", len(df) - len(clean_df))

print("\nPriority distribution:")
print(clean_df["priority"].value_counts())

# ------------------------------------------------------------
# 5. PREPARE TEXT
# ------------------------------------------------------------

clean_df["ticket_text"] = (
    clean_df["subject"] + " " + clean_df["body"]
)

X = clean_df["ticket_text"]
y = clean_df["priority"]

# ------------------------------------------------------------
# 6. TRAIN-TEST SPLIT
# ------------------------------------------------------------

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

print("\nTraining samples:", len(X_train))
print("Testing samples:", len(X_test))

# ------------------------------------------------------------
# 7. BUILD MODEL
# ------------------------------------------------------------

model = Pipeline([
    ("tfidf", TfidfVectorizer(
        max_features=10000,
        ngram_range=(1, 2),
        stop_words="english"
    )),
    ("classifier", LogisticRegression(
        max_iter=1000,
        class_weight="balanced",
        random_state=42
    ))
])

# ------------------------------------------------------------
# 8. TRAIN
# ------------------------------------------------------------

print("\nTraining experimental priority model...")

model.fit(X_train, y_train)

# ------------------------------------------------------------
# 9. EVALUATE
# ------------------------------------------------------------

y_pred = model.predict(X_test)

print("\n" + "=" * 60)
print("CLEAN DATASET PRIORITY MODEL RESULTS")
print("=" * 60)

print("\nAccuracy:")
print(round(accuracy_score(y_test, y_pred) * 100, 2), "%")

print("\nClassification Report:")
print(classification_report(y_test, y_pred))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

print("\nExperiment completed successfully!")