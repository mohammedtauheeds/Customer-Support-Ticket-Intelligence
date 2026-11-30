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

# Model 1 input
df["text_only"] = df["subject"] + " " + df["body"]

# Model 2 input: include category as additional information
df["category_text"] = (
    "Category: " + df["category"]
    + " Subject: " + df["subject"]
    + " Ticket: " + df["body"]
)


# -----------------------------------------
# SAME TRAIN / TEST SPLIT
# -----------------------------------------

X_train_text, X_test_text, y_train, y_test = train_test_split(
    df["text_only"],
    df["priority"],
    test_size=0.20,
    random_state=42,
    stratify=df["priority"]
)

X_train_category, X_test_category, _, _ = train_test_split(
    df["category_text"],
    df["priority"],
    test_size=0.20,
    random_state=42,
    stratify=df["priority"]
)


# -----------------------------------------
# MODEL TRAINING & EVALUATION FUNCTION
# -----------------------------------------

def evaluate_model(name, X_train, X_test, y_train, y_test):

    vectorizer = TfidfVectorizer(
        max_features=10000,
        ngram_range=(1, 2),
        stop_words="english"
    )

    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec = vectorizer.transform(X_test)

    model = LogisticRegression(
        max_iter=1000,
        class_weight="balanced",
        random_state=42
    )

    model.fit(X_train_vec, y_train)

    predictions = model.predict(X_test_vec)

    print("\n" + "=" * 65)
    print(name)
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


# -----------------------------------------
# MODEL 1: TEXT ONLY
# -----------------------------------------

evaluate_model(
    "MODEL 1 — TEXT ONLY",
    X_train_text,
    X_test_text,
    y_train,
    y_test
)


# -----------------------------------------
# MODEL 2: CATEGORY + TEXT
# -----------------------------------------

evaluate_model(
    "MODEL 2 — CATEGORY + TEXT",
    X_train_category,
    X_test_category,
    y_train,
    y_test
)