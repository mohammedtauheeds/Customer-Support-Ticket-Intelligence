# ============================================================
# CUSTOMER SUPPORT TICKET CLASSIFICATION
# TF-IDF + Logistic Regression
# Category + Priority Prediction
# ============================================================

import pandas as pd
import re
from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

import joblib


# ============================================================
# 1. PATH CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_PATH = BASE_DIR / "01_initial_data" / "cleaned ticket24-25.csv"

MODEL_DIR = BASE_DIR / "04_source_code" / "classification" / "models"

MODEL_DIR.mkdir(parents=True, exist_ok=True)

CATEGORY_MODEL_PATH = MODEL_DIR / "ticket_classifier.pkl"
PRIORITY_MODEL_PATH = MODEL_DIR / "priority_classifier.pkl"


# ============================================================
# 2. TEXT CLEANING
# ============================================================

def clean_text(text):

    if pd.isna(text):
        return ""

    text = str(text).lower()
    text = re.sub(r"http\S+", "", text)
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text)

    return text.strip()


# ============================================================
# 3. LOAD DATASET
# ============================================================

def load_dataset():

    print("Loading ticket dataset...")

    df = pd.read_csv(DATA_PATH)

    if "Unnamed: 0" in df.columns:
        df = df.drop(columns=["Unnamed: 0"])

    # Category cleaning
    df = df.dropna(subset=["category"])
    df = df[df["category"] != "No category provided"]

    # Priority cleaning
    df = df.dropna(subset=["priority"])

    # Normalize labels
    df["category"] = df["category"].astype(str).str.strip()
    df["priority"] = df["priority"].astype(str).str.strip().str.title()

    df["subject"] = df["subject"].fillna("")
    df["body"] = df["body"].fillna("")

    # Combine text
    df["ticket_text"] = (
        df["subject"].astype(str) + " " + df["body"].astype(str)
    )

    df["ticket_text"] = df["ticket_text"].apply(clean_text)

    df = df[df["ticket_text"].str.strip() != ""]

    print(f"Dataset loaded: {len(df)} tickets")
    print(f"Categories: {df['category'].nunique()}")
    print(f"Priorities: {df['priority'].nunique()}")
    print("\nPriority distribution:")
    print(df["priority"].value_counts())

    return df


# ============================================================
# 4. BUILD MODEL
# ============================================================

def build_model():

    model = Pipeline([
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

    return model


# ============================================================
# 5. EVALUATION FUNCTION
# ============================================================

def evaluate_model(model, X_test, y_test, model_name):

    predictions = model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)

    print("\n" + "=" * 60)
    print(f"{model_name} RESULTS")
    print("=" * 60)

    print(f"\nAccuracy: {accuracy:.4f} ({accuracy * 100:.2f}%)")

    print("\nClassification Report:")

    print(
        classification_report(
            y_test,
            predictions,
            zero_division=0
        )
    )

    print("\nConfusion Matrix:")

    print(confusion_matrix(y_test, predictions))

    return accuracy


# ============================================================
# 6. TRAIN CATEGORY MODEL
# ============================================================

def train_category_model(df):

    print("\n" + "=" * 60)
    print("TRAINING CATEGORY MODEL")
    print("=" * 60)

    X = df["ticket_text"]
    y = df["category"]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y
    )

    print(f"Training samples: {len(X_train)}")
    print(f"Testing samples: {len(X_test)}")

    model = build_model()

    print("\nTraining category model...")

    model.fit(X_train, y_train)

    evaluate_model(
        model,
        X_test,
        y_test,
        "CATEGORY CLASSIFICATION"
    )

    joblib.dump(model, CATEGORY_MODEL_PATH)

    print(f"\nCategory model saved: {CATEGORY_MODEL_PATH}")

    return model


# ============================================================
# 7. TRAIN PRIORITY MODEL
# ============================================================

def train_priority_model(df):

    print("\n" + "=" * 60)
    print("TRAINING PRIORITY MODEL")
    print("=" * 60)

    X = df["ticket_text"]
    y = df["priority"]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y
    )

    print(f"Training samples: {len(X_train)}")
    print(f"Testing samples: {len(X_test)}")

    model = build_model()

    print("\nTraining priority model...")

    model.fit(X_train, y_train)

    evaluate_model(
        model,
        X_test,
        y_test,
        "PRIORITY CLASSIFICATION"
    )

    joblib.dump(model, PRIORITY_MODEL_PATH)

    print(f"\nPriority model saved: {PRIORITY_MODEL_PATH}")

    return model


# ============================================================
# 8. PREDICT CATEGORY
# ============================================================

def predict_category(ticket_subject, ticket_body):

    if not CATEGORY_MODEL_PATH.exists():

        raise FileNotFoundError(
            "Category model not found. Train the models first."
        )

    model = joblib.load(CATEGORY_MODEL_PATH)

    text = clean_text(
        f"{ticket_subject} {ticket_body}"
    )

    prediction = model.predict([text])[0]

    probabilities = model.predict_proba([text])[0]

    confidence = max(probabilities) * 100

    return {
        "predicted_category": prediction,
        "confidence": round(confidence, 2)
    }


# ============================================================
# 9. PREDICT PRIORITY
# ============================================================

def predict_priority(ticket_subject, ticket_body):

    if not PRIORITY_MODEL_PATH.exists():

        raise FileNotFoundError(
            "Priority model not found. Train the models first."
        )

    model = joblib.load(PRIORITY_MODEL_PATH)

    text = clean_text(
        f"{ticket_subject} {ticket_body}"
    )

    prediction = model.predict([text])[0]

    probabilities = model.predict_proba([text])[0]

    confidence = max(probabilities) * 100

    return {
        "predicted_priority": prediction,
        "confidence": round(confidence, 2)
    }


# ============================================================
# 10. PREDICT BOTH CATEGORY AND PRIORITY
# ============================================================

def predict_ticket(ticket_subject, ticket_body):

    category_result = predict_category(
        ticket_subject,
        ticket_body
    )

    priority_result = predict_priority(
        ticket_subject,
      ticket_body
    )

    return {
        "category": category_result["predicted_category"],
        "category_confidence": category_result["confidence"],
        "priority": priority_result["predicted_priority"],
        "priority_confidence": priority_result["confidence"]
    }


# ============================================================
# 11. MAIN EXECUTION
# ============================================================

if __name__ == "__main__":

    df = load_dataset()

    train_category_model(df)

    train_priority_model(df)

    print("\n" + "=" * 60)
    print("TESTING SAMPLE TICKET")
    print("=" * 60)

    result = predict_ticket(
        "Internet is very slow",
        "My connection speed drops significantly every evening."
    )

    print("\nPrediction Results:")

    print(result)

    print("\nCategory and Priority training completed successfully!")