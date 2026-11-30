# ============================================================
# PRIORITY CLASSIFICATION EXPERIMENT
# Comparing multiple ML approaches
# ============================================================

import pandas as pd
from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import OneHotEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

# ============================================================
# 1. PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_PATH = BASE_DIR / "01_initial_data" / "cleaned ticket24-25.csv"


# ============================================================
# 2. LOAD DATA
# ============================================================

def load_data():

    print("Loading dataset...")

    df = pd.read_csv(DATA_PATH)

    # Remove unnecessary index
    if "Unnamed: 0" in df.columns:
        df = df.drop(columns=["Unnamed: 0"])

    # Remove missing priority
    df = df.dropna(subset=["priority"])

    # Exclude records with missing category
    df = df[df["category"] != "No category provided"]

    # Fill missing values
    text_columns = ["subject", "body"]
    categorical_columns = ["category", "city", "plan", "channel"]

    for col in text_columns + categorical_columns:
        df[col] = df[col].fillna("Unknown").astype(str)

    # Combine ticket text
    df["ticket_text"] = df["subject"] + " " + df["body"]

    print(f"Dataset loaded: {len(df)} tickets")

    return df


# ============================================================
# 3. EVALUATION
# ============================================================

def evaluate_model(model, X_train, X_test, y_train, y_test, name):

    print("\n" + "=" * 65)
    print(f"MODEL: {name}")
    print("=" * 65)

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)

    print(f"\nAccuracy: {accuracy:.4f} ({accuracy * 100:.2f}%)")

    print("\nClassification Report:")
    print(classification_report(y_test, predictions, zero_division=0))

    print("\nConfusion Matrix:")
    print(confusion_matrix(y_test, predictions))

    return model


# ============================================================
# 4. PREPARE DATA
# ============================================================

def run_experiment():

    df = load_data()

    target = df["priority"]

    # Features
    text_features = df["ticket_text"]

    categorical_features = [
        "category",
        "city",
        "plan",
        "channel"
    ]

    X_train_idx, X_test_idx = train_test_split(
        df.index,
        test_size=0.20,
        random_state=42,
        stratify=target
    )

    y_train = target.loc[X_train_idx]
    y_test = target.loc[X_test_idx]

    # --------------------------------------------------------
    # MODEL 1: TEXT ONLY
    # --------------------------------------------------------

    print("\n\nMODEL 1: TEXT ONLY")

    text_model = Pipeline([
        (
            "tfidf",
            TfidfVectorizer(
                max_features=10000,
                ngram_range=(1, 2),
                stop_words="english"
            )
        ),
        (
            "classifier",
            LogisticRegression(
                max_iter=1000,
                class_weight="balanced",
                random_state=42
            )
        )
    ])

    evaluate_model(
        text_model,
        text_features.loc[X_train_idx],
        text_features.loc[X_test_idx],
        y_train,
        y_test,
        "TEXT ONLY"
    )

    # --------------------------------------------------------
    # MODEL 2: CATEGORICAL FEATURES ONLY
    # --------------------------------------------------------

    print("\n\nMODEL 2: CATEGORICAL FEATURES ONLY")

    categorical_model = Pipeline([
        (
            "encoder",
            OneHotEncoder(handle_unknown="ignore")
        ),
        (
            "classifier",
            LogisticRegression(
                max_iter=1000,
                class_weight="balanced",
                random_state=42
            )
        )
    ])

    evaluate_model(
        categorical_model,
        df[categorical_features].loc[X_train_idx],
        df[categorical_features].loc[X_test_idx],
        y_train,
        y_test,
        "CATEGORY + CITY + PLAN + CHANNEL"
    )

    # --------------------------------------------------------
    # MODEL 3: TEXT + CATEGORICAL FEATURES
    # --------------------------------------------------------

    print("\n\nMODEL 3: TEXT + CATEGORICAL FEATURES")

    combined_preprocessor = ColumnTransformer([
        (
            "text",
            TfidfVectorizer(
                max_features=10000,
                ngram_range=(1, 2),
                stop_words="english"
            ),
            "ticket_text"
        ),
        (
            "categorical",
            OneHotEncoder(handle_unknown="ignore"),
            categorical_features
        )
    ])

    combined_model = Pipeline([
        (
            "features",
            combined_preprocessor
        ),
        (
            "classifier",
            LogisticRegression(
                max_iter=1000,
                class_weight="balanced",
                random_state=42
            )
        )
    ])

    evaluate_model(
        combined_model,
        df[["ticket_text"] + categorical_features].loc[X_train_idx],
        df[["ticket_text"] + categorical_features].loc[X_test_idx],
        y_train,
        y_test,
        "TEXT + CATEGORY + CITY + PLAN + CHANNEL"
    )


# ============================================================
# 5. MAIN
# ============================================================

if __name__ == "__main__":

    run_experiment()

    print("\nPriority experiments completed!")