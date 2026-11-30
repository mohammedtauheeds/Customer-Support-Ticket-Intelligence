# ============================================================
# CUSTOMER SUPPORT TICKET TREND & OUTAGE ANALYSIS
# ============================================================

import pandas as pd
from pathlib import Path


# ============================================================
# 1. PATH CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_PATH = BASE_DIR / "01_initial_data" / "cleaned ticket24-25.csv"

OUTPUT_DIR = BASE_DIR / "02_evaluation" / "trend_analysis"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# Network-related categories used for potential outage detection
NETWORK_CATEGORIES = [
    "No Internet / Connection Down",
    "Slow Speed",
]


# ============================================================
# 2. LOAD DATA
# ============================================================

def load_data():

    print("Loading ticket dataset...")

    df = pd.read_csv(DATA_PATH)

    # Remove unwanted index column
    if "Unnamed: 0" in df.columns:
        df = df.drop(columns=["Unnamed: 0"])

    # Convert date column
    df["created_at"] = pd.to_datetime(
    df["created_at"],
    format="%d-%m-%Y %H:%M",
    errors="coerce"
    )

    # Remove rows with invalid dates
    df = df.dropna(subset=["created_at"])

    # Extract date and month
    df["ticket_date"] = df["created_at"].dt.date
    df["month"] = df["created_at"].dt.to_period("M").astype(str)

    print(f"Tickets loaded: {len(df)}")

    return df


# ============================================================
# 3. DAILY TICKET TREND
# ============================================================

def daily_ticket_trend(df):

    daily = (
        df.groupby("ticket_date")
        .size()
        .reset_index(name="ticket_count")
    )

    daily["ticket_date"] = pd.to_datetime(daily["ticket_date"])

    return daily.sort_values("ticket_date")


# ============================================================
# 4. MONTHLY TICKET TREND
# ============================================================

def monthly_ticket_trend(df):

    monthly = (
        df.groupby("month")
        .size()
        .reset_index(name="ticket_count")
    )

    return monthly.sort_values("month")


# ============================================================
# 5. CATEGORY TREND BY MONTH
# ============================================================

def category_monthly_trend(df):

    result = (
        df.groupby(["month", "category"])
        .size()
        .reset_index(name="ticket_count")
    )

    return result.sort_values(["month", "ticket_count"], ascending=[True, False])


# ============================================================
# 6. CITY-WISE TICKET ANALYSIS
# ============================================================

def city_ticket_analysis(df):

    result = (
        df.groupby("city")
        .size()
        .reset_index(name="ticket_count")
        .sort_values("ticket_count", ascending=False)
    )

    return result


# ============================================================
# 7. DETECT GENERAL TICKET SPIKES
# ============================================================

def detect_ticket_spikes(daily):

    daily = daily.copy()

    # Historical rolling baseline
    daily["rolling_mean"] = (
        daily["ticket_count"]
        .rolling(window=7, min_periods=3)
        .mean()
    )

    daily["rolling_std"] = (
        daily["ticket_count"]
        .rolling(window=7, min_periods=3)
        .std()
    )

    daily["spike_threshold"] = (
        daily["rolling_mean"] + 2 * daily["rolling_std"]
    )

    daily["ticket_spike"] = (
        daily["ticket_count"] > daily["spike_threshold"]
    )

    spikes = daily[daily["ticket_spike"]].copy()

    return spikes


# ============================================================
# 8. POTENTIAL NETWORK OUTAGE DETECTION
# ============================================================

def detect_network_spikes(df):

    network_df = df[
        df["category"].isin(NETWORK_CATEGORIES)
    ].copy()

    daily_network = (
        network_df.groupby("ticket_date")
        .size()
        .reset_index(name="network_ticket_count")
    )

    daily_network["ticket_date"] = pd.to_datetime(
        daily_network["ticket_date"]
    )

    daily_network = daily_network.sort_values("ticket_date")

    # Rolling baseline
    daily_network["rolling_mean"] = (
        daily_network["network_ticket_count"]
        .rolling(window=7, min_periods=3)
        .mean()
    )

    daily_network["rolling_std"] = (
        daily_network["network_ticket_count"]
        .rolling(window=7, min_periods=3)
        .std()
    )

    daily_network["spike_threshold"] = (
        daily_network["rolling_mean"]
        + 2 * daily_network["rolling_std"]
    )

    daily_network["potential_outage"] = (
        daily_network["network_ticket_count"]
        > daily_network["spike_threshold"]
    )

    potential_outages = daily_network[
        daily_network["potential_outage"]
    ].copy()

    return daily_network, potential_outages


# ============================================================
# 9. CITY + NETWORK SPIKE ANALYSIS
# ============================================================

def city_network_analysis(df):

    network_df = df[
        df["category"].isin(NETWORK_CATEGORIES)
    ]

    result = (
        network_df.groupby("city")
        .size()
        .reset_index(name="network_ticket_count")
        .sort_values("network_ticket_count", ascending=False)
    )

    return result


# ============================================================
# 10. SAVE REPORTS
# ============================================================

def save_reports(
    daily,
    monthly,
    category_monthly,
    city,
    general_spikes,
    daily_network,
    potential_outages,
    city_network
):

    daily.to_csv(
        OUTPUT_DIR / "daily_ticket_trend.csv",
        index=False
    )

    monthly.to_csv(
        OUTPUT_DIR / "monthly_ticket_trend.csv",
        index=False
    )

    category_monthly.to_csv(
        OUTPUT_DIR / "category_monthly_trend.csv",
        index=False
    )

    city.to_csv(
        OUTPUT_DIR / "city_ticket_analysis.csv",
        index=False
    )

    general_spikes.to_csv(
        OUTPUT_DIR / "general_ticket_spikes.csv",
        index=False
    )

    daily_network.to_csv(
        OUTPUT_DIR / "daily_network_ticket_trend.csv",
        index=False
    )

    potential_outages.to_csv(
        OUTPUT_DIR / "potential_network_outages.csv",
        index=False
    )

    city_network.to_csv(
        OUTPUT_DIR / "city_network_analysis.csv",
        index=False
    )

    print("\nReports saved in:")
    print(OUTPUT_DIR)


# ============================================================
# 11. MAIN
# ============================================================

def main():

    df = load_data()

    print("\nAnalyzing ticket trends...")

    daily = daily_ticket_trend(df)
    monthly = monthly_ticket_trend(df)
    category_monthly = category_monthly_trend(df)
    city = city_ticket_analysis(df)

    print("\nDetecting ticket spikes...")

    general_spikes = detect_ticket_spikes(daily)

    print("\nAnalyzing potential network outages...")

    daily_network, potential_outages = detect_network_spikes(df)

    city_network = city_network_analysis(df)

    # Display monthly trend
    print("\n" + "=" * 60)
    print("MONTHLY TICKET TREND")
    print("=" * 60)

    print(monthly.to_string(index=False))

    # Display top cities
    print("\n" + "=" * 60)
    print("TOP 10 CITIES BY TICKET VOLUME")
    print("=" * 60)

    print(city.head(10).to_string(index=False))

    # Display general spikes
    print("\n" + "=" * 60)
    print("GENERAL TICKET SPIKES")
    print("=" * 60)

    print(f"Spike days detected: {len(general_spikes)}")

    if not general_spikes.empty:
        print(general_spikes.to_string(index=False))

    # Display network spikes
    print("\n" + "=" * 60)
    print("POTENTIAL NETWORK OUTAGE DAYS")
    print("=" * 60)

    print(f"Potential outage days detected: {len(potential_outages)}")

    if not potential_outages.empty:
        print(potential_outages.to_string(index=False))

    # Save outputs
    save_reports(
        daily,
        monthly,
        category_monthly,
        city,
        general_spikes,
        daily_network,
        potential_outages,
        city_network
    )

    print("\nTrend & Outage Analysis completed successfully!")


if __name__ == "__main__":
    main()