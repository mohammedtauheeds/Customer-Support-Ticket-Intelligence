# ============================================================
# CUSTOMER SUPPORT TICKET SLA ANALYTICS
# ============================================================

import pandas as pd
from pathlib import Path


# ============================================================
# 1. PATH CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_PATH = BASE_DIR / "01_initial_data" / "cleaned ticket24-25.csv"
SLA_PATH = BASE_DIR / "00_reference_data" / "sla_matrix.csv"

OUTPUT_DIR = BASE_DIR / "02_evaluation" / "sla_analytics"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# 2. LOAD DATA
# ============================================================

def load_data():

    print("Loading ticket dataset and SLA matrix...")

    tickets = pd.read_csv(DATA_PATH)
    sla_matrix = pd.read_csv(SLA_PATH)

    # Remove unwanted index column
    if "Unnamed: 0" in tickets.columns:
        tickets = tickets.drop(columns=["Unnamed: 0"])

    # Remove records with missing priority
    tickets = tickets.dropna(subset=["priority"])

    print(f"Tickets loaded: {len(tickets)}")

    return tickets, sla_matrix


# ============================================================
# 3. APPLY SLA RULES
# ============================================================

def calculate_sla(tickets, sla_matrix):

    print("\nCalculating SLA performance...")

    # Merge SLA thresholds using ticket priority
    tickets = tickets.merge(
        sla_matrix,
        on="priority",
        how="left"
    )

    # First Response SLA status
    tickets["first_response_sla_met"] = (
        tickets["first_response_minutes"]
        <= tickets["first_response_sla_min"]
    )

    # Resolution SLA status
    tickets["resolution_sla_met"] = (
        tickets["resolution_hours"]
        <= tickets["resolution_sla_hours"]
    )

    # Combined SLA status
    tickets["overall_sla_met"] = (
        tickets["first_response_sla_met"]
        & tickets["resolution_sla_met"]
    )

    return tickets


# ============================================================
# 4. GENERATE OVERALL SLA METRICS
# ============================================================

def generate_overall_metrics(tickets):

    total_tickets = len(tickets)

    metrics = {
        "total_tickets": total_tickets,

        "first_response_sla_met": int(
            tickets["first_response_sla_met"].sum()
        ),

        "first_response_sla_breached": int(
            (~tickets["first_response_sla_met"]).sum()
        ),

        "first_response_compliance_pct": round(
            tickets["first_response_sla_met"].mean() * 100, 2
        ),

        "resolution_sla_met": int(
            tickets["resolution_sla_met"].sum()
        ),

        "resolution_sla_breached": int(
            (~tickets["resolution_sla_met"]).sum()
        ),

        "resolution_compliance_pct": round(
            tickets["resolution_sla_met"].mean() * 100, 2
        ),

        "overall_sla_met": int(
            tickets["overall_sla_met"].sum()
        ),

        "overall_sla_breached": int(
            (~tickets["overall_sla_met"]).sum()
        ),

        "overall_compliance_pct": round(
            tickets["overall_sla_met"].mean() * 100, 2
        ),

        "average_first_response_minutes": round(
            tickets["first_response_minutes"].mean(), 2
        ),

        "average_resolution_hours": round(
            tickets["resolution_hours"].mean(), 2
        )
    }

    return pd.DataFrame([metrics])


# ============================================================
# 5. SLA BY PRIORITY
# ============================================================

def sla_by_priority(tickets):

    result = tickets.groupby("priority").agg(
        total_tickets=("ticket_id", "count"),
        first_response_met=("first_response_sla_met", "sum"),
        resolution_met=("resolution_sla_met", "sum"),
        overall_met=("overall_sla_met", "sum"),
        avg_first_response_minutes=("first_response_minutes", "mean"),
        avg_resolution_hours=("resolution_hours", "mean")
    ).reset_index()

    result["first_response_compliance_pct"] = (
        result["first_response_met"] / result["total_tickets"] * 100
    )

    result["resolution_compliance_pct"] = (
        result["resolution_met"] / result["total_tickets"] * 100
    )

    result["overall_compliance_pct"] = (
        result["overall_met"] / result["total_tickets"] * 100
    )

    return result.round(2)


# ============================================================
# 6. SLA BY CATEGORY
# ============================================================

def sla_by_category(tickets):

    result = tickets.groupby("category").agg(
        total_tickets=("ticket_id", "count"),
        first_response_met=("first_response_sla_met", "sum"),
        resolution_met=("resolution_sla_met", "sum"),
        overall_met=("overall_sla_met", "sum"),
        avg_first_response_minutes=("first_response_minutes", "mean"),
        avg_resolution_hours=("resolution_hours", "mean")
    ).reset_index()

    result["first_response_compliance_pct"] = (
        result["first_response_met"] / result["total_tickets"] * 100
    )

    result["resolution_compliance_pct"] = (
        result["resolution_met"] / result["total_tickets"] * 100
    )

    result["overall_compliance_pct"] = (
        result["overall_met"] / result["total_tickets"] * 100
    )

    return result.round(2).sort_values("overall_compliance_pct")


# ============================================================
# 7. IDENTIFY SLA BREACHES
# ============================================================

def get_sla_breaches(tickets):

    breaches = tickets[
        ~tickets["overall_sla_met"]
    ].copy()

    breaches["breach_type"] = breaches.apply(
        lambda row:
        "Both SLAs breached"
        if not row["first_response_sla_met"]
        and not row["resolution_sla_met"]
        else (
            "First response breached"
            if not row["first_response_sla_met"]
            else "Resolution breached"
        ),
        axis=1
    )

    return breaches


# ============================================================
# 8. SAVE REPORTS
# ============================================================

def save_reports(
    overall,
    priority,
    category,
    breaches,
    tickets
):

    overall.to_csv(
        OUTPUT_DIR / "overall_sla_metrics.csv",
        index=False
    )

    priority.to_csv(
        OUTPUT_DIR / "sla_by_priority.csv",
        index=False
    )

    category.to_csv(
        OUTPUT_DIR / "sla_by_category.csv",
        index=False
    )

    breaches.to_csv(
        OUTPUT_DIR / "sla_breached_tickets.csv",
        index=False
    )

    tickets.to_csv(
        OUTPUT_DIR / "tickets_with_sla_status.csv",
        index=False
    )

    print("\nReports saved in:")
    print(OUTPUT_DIR)


# ============================================================
# 9. MAIN EXECUTION
# ============================================================

def main():

    tickets, sla_matrix = load_data()

    tickets = calculate_sla(tickets, sla_matrix)

    overall = generate_overall_metrics(tickets)
    priority = sla_by_priority(tickets)
    category = sla_by_category(tickets)
    breaches = get_sla_breaches(tickets)

    # Display results
    print("\n" + "=" * 60)
    print("OVERALL SLA PERFORMANCE")
    print("=" * 60)

    print(overall.to_string(index=False))

    print("\n" + "=" * 60)
    print("SLA PERFORMANCE BY PRIORITY")
    print("=" * 60)

    print(priority.to_string(index=False))

    print("\n" + "=" * 60)
    print("SLA PERFORMANCE BY CATEGORY")
    print("=" * 60)

    print(category.to_string(index=False))

    print("\n" + "=" * 60)
    print("SLA BREACH SUMMARY")
    print("=" * 60)

    print(f"Total breached tickets: {len(breaches)}")

    if not breaches.empty:
        print("\nBreach types:")
        print(breaches["breach_type"].value_counts().to_string())

    # Save output files
    save_reports(
        overall,
        priority,
        category,
        breaches,
        tickets
    )

    print("\nSLA Analytics completed successfully!")


if __name__ == "__main__":
    main()