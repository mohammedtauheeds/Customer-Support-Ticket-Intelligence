import pandas as pd
from pathlib import Path


# ============================================================
# PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

INPUT_FILE = BASE_DIR / "01_initial_data" / "cleaned ticket24-25.csv"
OUTPUT_DIR = BASE_DIR / "02_evaluation"
OUTPUT_FILE = OUTPUT_DIR / "spike_detection_results.csv"


# ============================================================
# SPIKE DETECTOR
# ============================================================

def detect_ticket_spikes(
    df,
    date_column="created_at",
    category_column="category",
    window=7,
    threshold=2,
    outage_ratio=0.70
):
    """
    Detect daily ticket volume spikes and potential network outages.

    A volume spike is flagged when daily ticket volume exceeds:
    rolling mean + (threshold * rolling standard deviation).

    A potential outage is flagged when:
    1. A ticket volume spike is detected.
    2. At least outage_ratio of tickets are connectivity-related.
    """

    df = df.copy()

    # Parse dates correctly
    df[date_column] = pd.to_datetime(
        df[date_column],
        format="mixed",
        dayfirst=True,
        errors="coerce"
    )

    df = df.dropna(subset=[date_column, category_column])

    # Extract date
    df["date"] = df[date_column].dt.date

    # Connectivity-related categories
    connectivity_categories = [
        "No Internet / Connection Down",
        "Slow Speed",
        "Router / Device Issue"
    ]

    # Mark connectivity-related tickets
    df["is_connectivity"] = df[category_column].isin(
        connectivity_categories
    )

    # Daily total tickets
    daily_counts = (
        df.groupby("date")
        .size()
        .reset_index(name="ticket_count")
    )

    # Daily connectivity tickets
    connectivity_counts = (
        df.groupby("date")["is_connectivity"]
        .sum()
        .reset_index(name="connectivity_count")
    )

    # Merge daily counts
    daily_counts = daily_counts.merge(
        connectivity_counts,
        on="date"
    )

    # Convert date to datetime
    daily_counts["date"] = pd.to_datetime(
        daily_counts["date"]
    )

    daily_counts = daily_counts.sort_values("date")

    # Connectivity percentage
    daily_counts["connectivity_ratio"] = (
        daily_counts["connectivity_count"]
        / daily_counts["ticket_count"]
    )

    # Rolling statistics (exclude current day)
    daily_counts["rolling_mean"] = (
        daily_counts["ticket_count"]
        .shift(1)
        .rolling(window=window, min_periods=3)
        .mean()
    )

    daily_counts["rolling_std"] = (
        daily_counts["ticket_count"]
        .shift(1)
        .rolling(window=window, min_periods=3)
        .std()
    )

    # Spike threshold
    daily_counts["spike_threshold"] = (
        daily_counts["rolling_mean"]
        + threshold * daily_counts["rolling_std"]
    )

    # Volume spike detection
    daily_counts["is_spike"] = (
        daily_counts["ticket_count"]
        > daily_counts["spike_threshold"]
    )

    # Potential outage detection
    daily_counts["potential_outage"] = (
        daily_counts["is_spike"]
        & (daily_counts["connectivity_ratio"] >= outage_ratio)
    )

    # Event classification
    daily_counts["event_type"] = "Normal"

    daily_counts.loc[
        daily_counts["is_spike"],
        "event_type"
    ] = "General Ticket Spike"

    daily_counts.loc[
        daily_counts["potential_outage"],
        "event_type"
    ] = "Potential Network Outage"

    return daily_counts


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 60)
    print("TICKET SPIKE DETECTION")
    print("=" * 60)

    # Load dataset
    df = pd.read_csv(INPUT_FILE)

    print("Total tickets:", len(df))

    # Detect date column
    possible_date_columns = [
        "created_date",
        "created_at",
        "date",
        "ticket_date"
    ]

    date_column = None

    for column in possible_date_columns:
        if column in df.columns:
            date_column = column
            break

    if date_column is None:
        print("\nERROR: No suitable date column found.")
        print("Available columns:")
        print(df.columns.tolist())
        return

    print("Using date column:", date_column)

    # Run spike detection
    results = detect_ticket_spikes(
        df,
        date_column=date_column,
        window=7,
        threshold=2
    )

    # Display spikes
    spikes = results[results["is_spike"] == True]

    print("\n" + "=" * 60)
    print("SPIKE DETECTION RESULTS")
    print("=" * 60)

    print("Days analyzed:", len(results))
    print("Spike days detected:", len(spikes))

    if not spikes.empty:

        print("\nDetected Spike Days:")
        print(
            spikes[
                [
                    "date",
                    "ticket_count",
                    "connectivity_count",
                    "connectivity_ratio",
                    "rolling_mean",
                    "spike_threshold",
                    "event_type"
                ]
                ].to_string(index=False)
        )

    else:
        print("\nNo spikes detected.")

    # Save results
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    results.to_csv(OUTPUT_FILE, index=False)

    print("\nResults saved to:")
    print(OUTPUT_FILE)

    print("\n" + "=" * 60)
    print("SPIKE DETECTION COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    main()