import os
import re
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans


# =========================================================
# PATH CONFIGURATION
# =========================================================

BASE_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "../..")
)

DATA_PATH = os.path.join(
    BASE_DIR,
    "01_initial_data",
    "cleaned ticket24-25.csv"
)

OUTPUT_DIR = os.path.join(
    BASE_DIR,
    "02_evaluation",
    "topic_discovery"
)

os.makedirs(OUTPUT_DIR, exist_ok=True)


# =========================================================
# TEXT CLEANING
# =========================================================

def clean_text(text):
    """Clean ticket text before topic discovery."""

    if pd.isna(text):
        return ""

    text = str(text).lower()
    text = re.sub(r"http\S+|www\S+", "", text)
    text = re.sub(r"[^a-z\s]", " ", text)
    text = re.sub(r"\s+", " ", text)

    return text.strip()


# =========================================================
# TOPIC DISCOVERY CLASS
# =========================================================

class TopicAnalyzer:

    def __init__(self, n_topics=10):

        self.n_topics = n_topics

        self.vectorizer = TfidfVectorizer(
            max_features=5000,
            stop_words="english",
            ngram_range=(1, 2),
            min_df=5,
            max_df=0.90
        )

        self.model = KMeans(
            n_clusters=n_topics,
            random_state=42,
            n_init=10
        )

    # -----------------------------------------------------
    # LOAD DATA
    # -----------------------------------------------------

    def load_data(self):

        print("Loading ticket dataset...")

        df = pd.read_csv(DATA_PATH)

        print(f"Tickets loaded: {len(df)}")

        # Combine subject and ticket body
        if "subject" in df.columns and "body" in df.columns:

            df["ticket_text"] = (
                df["subject"].fillna("").astype(str)
                + " "
                + df["body"].fillna("").astype(str)
            )

        elif "body" in df.columns:

            df["ticket_text"] = df["body"].fillna("").astype(str)

        elif "subject" in df.columns:

            df["ticket_text"] = df["subject"].fillna("").astype(str)

        else:

            raise ValueError(
                "Dataset must contain either subject or body columns."
            )

        df["cleaned_text"] = df["ticket_text"].apply(clean_text)

        df = df[df["cleaned_text"].str.strip() != ""].copy()

        return df

    # -----------------------------------------------------
    # DISCOVER TOPICS
    # -----------------------------------------------------

    def discover_topics(self, df):

        print("\nPreparing text data...")

        X = self.vectorizer.fit_transform(df["cleaned_text"])

        print("Running KMeans clustering...")

        df["topic_id"] = self.model.fit_predict(X)

        print("\nExtracting topic keywords...")

        feature_names = self.vectorizer.get_feature_names_out()

        topic_keywords = {}

        for topic_id in range(self.n_topics):

            center = self.model.cluster_centers_[topic_id]

            top_indices = center.argsort()[-10:][::-1]

            keywords = [
                feature_names[index]
                for index in top_indices
            ]

            topic_keywords[topic_id] = keywords

        df["topic_keywords"] = df["topic_id"].map(
            lambda topic: ", ".join(topic_keywords[topic])
        )

        return df, topic_keywords

    # -----------------------------------------------------
    # TOPIC SUMMARY
    # -----------------------------------------------------

    def generate_topic_summary(self, df, topic_keywords):

        topic_summary = (
            df.groupby("topic_id")
            .agg(
                ticket_count=("topic_id", "count"),
                representative_keywords=("topic_keywords", "first")
            )
            .reset_index()
        )

        topic_summary["percentage"] = (
            topic_summary["ticket_count"] / len(df) * 100
        ).round(2)

        topic_summary = topic_summary.sort_values(
            by="ticket_count",
            ascending=False
        )

        return topic_summary

    # -----------------------------------------------------
    # SAVE RESULTS
    # -----------------------------------------------------

    def save_results(self, df, topic_summary):

        ticket_output = os.path.join(
            OUTPUT_DIR,
            "tickets_with_topics.csv"
        )

        summary_output = os.path.join(
            OUTPUT_DIR,
            "topic_summary.csv"
        )

        df.to_csv(ticket_output, index=False)

        topic_summary.to_csv(summary_output, index=False)

        print("\nResults saved:")
        print(ticket_output)
        print(summary_output)

    # -----------------------------------------------------
    # RUN COMPLETE PIPELINE
    # -----------------------------------------------------

    def run(self):

        df = self.load_data()

        df, topic_keywords = self.discover_topics(df)

        topic_summary = self.generate_topic_summary(
            df,
            topic_keywords
        )

        self.save_results(
            df,
            topic_summary
        )

        print("\n" + "=" * 60)
        print("TOPIC DISCOVERY RESULTS")
        print("=" * 60)

        print(topic_summary.to_string(index=False))

        print("\nTopic keywords:")

        for topic_id, keywords in topic_keywords.items():

            print(f"\nTopic {topic_id}:")
            print(", ".join(keywords))

        print("\nTopic Discovery completed successfully!")


# =========================================================
# MAIN
# =========================================================

if __name__ == "__main__":

    analyzer = TopicAnalyzer(n_topics=10)

    analyzer.run()