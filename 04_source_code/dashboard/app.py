import os
import pandas as pd
import streamlit as st
import plotly.express as px
import sys
from pathlib import Path
import requests
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "04_source_code"))



# =========================================================
# CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Customer Support Ticket Intelligence",
    page_icon="🎫",
    layout="wide"
)

BASE_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "../..")
)

EVALUATION_DIR = os.path.join(BASE_DIR, "02_evaluation")

SLA_DIR = os.path.join(EVALUATION_DIR, "sla_analytics")
TREND_DIR = os.path.join(EVALUATION_DIR, "trend_analysis")
TOPIC_DIR = os.path.join(EVALUATION_DIR, "topic_discovery")


# =========================================================
# HELPER FUNCTIONS
# =========================================================

@st.cache_data
def load_csv(path):

    if os.path.exists(path):
        return pd.read_csv(path)

    return pd.DataFrame()


def load_report(folder, filename):

    return load_csv(os.path.join(folder, filename))


# =========================================================
# LOAD REPORTS
# =========================================================

overall_sla = load_report(
    SLA_DIR,
    "overall_sla_metrics.csv"
)

sla_priority = load_report(
    SLA_DIR,
    "sla_by_priority.csv"
)

sla_category = load_report(
    SLA_DIR,
    "sla_by_category.csv"
)

sla_breaches = load_report(
    SLA_DIR,
    "sla_breached_tickets.csv"
)

monthly_trend = load_report(
    TREND_DIR,
    "monthly_ticket_trend.csv"
)

daily_trend = load_report(
    TREND_DIR,
    "daily_ticket_trend.csv"
)

city_analysis = load_report(
    TREND_DIR,
    "city_ticket_analysis.csv"
)

ticket_spikes = load_report(
    TREND_DIR,
    "general_ticket_spikes.csv"
)

network_outages = load_report(
    TREND_DIR,
    "potential_network_outages.csv"
)

city_network = load_report(
    TREND_DIR,
    "city_network_analysis.csv"
)

topic_summary = load_report(
    TOPIC_DIR,
    "topic_summary.csv"
)

tickets_topics = load_report(
    TOPIC_DIR,
    "tickets_with_topics.csv"
)


# =========================================================
# HEADER
# =========================================================

st.title("🎫 Customer Support Ticket Intelligence")

st.markdown(
    """
    ### Airwave Fibernet Analytics Dashboard

    Analyze customer tickets, service performance, SLA compliance,
    trends, emerging topics, and potential network issue spikes.
    """
)

st.divider()


# =========================================================
# SIDEBAR
# =========================================================

st.sidebar.title("Dashboard Navigation")

section = st.sidebar.radio(
    "Select Dashboard Section",
    [
    "Submit a Ticket",
    "Ticket Management",
    "Overview",
    "SLA Analytics",
    "Ticket Trends",
    "Network Spikes",
    "Topic Discovery",
    "City Analysis",
    "Ticket Explorer"
    ]
)


# =========================================================
# HELPER: FIND METRIC
# =========================================================

def get_metric(df, possible_names, default=0):

    if df.empty:
        return default

    for name in possible_names:

        if name in df.columns:

            try:
                return df[name].iloc[0]
            except Exception:
                pass

    return default

# =========================================================
# SUBMIT A TICKET
# =========================================================

if section == "Submit a Ticket":

    st.header("Submit a Customer Support Ticket")

    st.write("Describe your issue and our AI system will analyze it.")

    with st.form("ticket_submission_form"):

        customer_name = st.text_input("Your Name")

        customer_email = st.text_input("Email Address")

        ticket_subject = st.text_input("Issue Subject")

        ticket_description = st.text_area(
            "Describe Your Problem",
            height=150,
            placeholder="Explain your internet or service problem here..."
        )

        city = st.text_input("City")

        channel = st.selectbox(
            "Contact Channel",
            ["Web App", "Email", "WhatsApp", "Phone"]
        )

        submitted = st.form_submit_button("Submit Ticket")

    if submitted:
        if not ticket_subject.strip() or not ticket_description.strip():
            st.error("Please enter both the subject and problem description.")

        else:

            with st.spinner("AI is analyzing your ticket..."):
                try:
                    payload = {
                        "customer_name": customer_name,
                        "customer_email": customer_email,
                        "subject": ticket_subject,
                        "description": ticket_description,
                        "city": city,
                        "channel": channel,
                        "plan": None
                    }

                    response = requests.post(
                        "http://127.0.0.1:8000/tickets",
                        json=payload,
                        timeout=120
                    )

                    response.raise_for_status()
                    result = response.json()

                    st.success(
                        f"Ticket submitted successfully! Ticket ID: {result.get('ticket_id')}"
                    )

                    st.subheader("Ticket Analysis")

                    classification = result.get("classification", {})

                    col1, col2 = st.columns(2)

                    with col1:
                        st.metric(
                            "Predicted Category",
                            classification.get("category", "Unknown")
                        )

                    with col2:
                        st.metric(
                            "Predicted Priority",
                            classification.get("priority", "Unknown")
                        )

                    st.subheader("AI Summary")
                    st.write(result.get("summary", "No summary available."))

                    st.subheader("Suggested Reply")
                    st.info(result.get("suggested_reply", "No reply generated."))

                    st.subheader("Alert Flags")
                    st.write(result.get("alert_flags", []))

                except requests.exceptions.ConnectionError:
                    st.error("Cannot connect to the API. Please start the FastAPI server first.")

                except requests.exceptions.Timeout:
                    st.error("The AI processing took too long. Please try again.")

                except requests.exceptions.HTTPError as e:
                    st.error(f"API error: {e}")

                except Exception as e:
                    st.error(f"Ticket processing failed: {e}")
# =========================================================
# TICKET MANAGEMENT
# =========================================================

if section == "Ticket Management":

    st.header("Ticket Management")

    response = requests.get("http://127.0.0.1:8000/tickets", timeout=10)
    response.raise_for_status()
    tickets = response.json().get("tickets", [])

    status_filter = st.selectbox(
        "Filter by Status",
        ["All", "Open", "In Progress", "Resolved"]
    )

    if not tickets:
        st.info("No tickets have been submitted yet.")

    else:

        st.write(f"Total tickets: {len(tickets)}")

        filtered_tickets = tickets

        if status_filter != "All":
            filtered_tickets = [
                ticket for ticket in tickets
                if ticket["status"] == status_filter
            ]
    
        for ticket in filtered_tickets:
            with st.expander(
                f"Ticket #{ticket['id']} | {ticket['subject']} | {ticket['priority']}"
                ):

                st.write("**Customer:**", ticket["customer_name"])
                st.write("**Email:**", ticket["customer_email"])
                st.write("**Category:**", ticket["category"])
                st.write("**Priority:**", ticket["priority"])
                st.write("**Status:**", ticket["status"])
                st.write("**Created:**", ticket["created_at"])

                st.subheader("Description")
                st.write(ticket["description"])

                st.subheader("AI Summary")
                st.write(ticket["summary"])

                st.subheader("Suggested Reply")
                st.write(ticket["suggested_reply"])

                new_status = st.selectbox(
                    "Update Status",
                    ["Open", "In Progress", "Resolved"],
                    index=["Open", "In Progress", "Resolved"].index(ticket["status"]),
                    key=f"status_{ticket['id']}"
                )

                if st.button("Update Status", key=f"update_{ticket['id']}"):
                    try:
                        response = requests.patch(
                            f"http://127.0.0.1:8000/tickets/{ticket['id']}/status",
                            json={"status": new_status},
                            timeout=10
                        )
                        response.raise_for_status()
                        st.success(f"Ticket #{ticket['id']} updated to {new_status}")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Failed to update ticket status: {e}")
# =========================================================
# OVERVIEW
# =========================================================

if section == "Overview":

    st.header("📊 Overall Project Overview")

    total_tickets = 10815

    total_sla_breaches = 2280

    first_response_compliance = 95.17

    resolution_compliance = 82.92

    overall_compliance = 78.92

    network_spike_count = len(network_outages)

    topic_count = len(topic_summary)

    # KPI cards
    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Tickets",
        f"{total_tickets:,}"
    )

    col2.metric(
        "First Response SLA",
        f"{first_response_compliance:.2f}%"
    )

    col3.metric(
        "Resolution SLA",
        f"{resolution_compliance:.2f}%"
    )

    col4.metric(
        "Overall SLA Compliance",
        f"{overall_compliance:.2f}%"
    )

    col5, col6, col7 = st.columns(3)

    col5.metric(
        "SLA Breached Tickets",
        f"{total_sla_breaches:,}"
    )

    col6.metric(
        "Potential Network Spike Days",
        network_spike_count
    )

    col7.metric(
        "Discovered Topics",
        topic_count
    )

    st.divider()

    # Monthly tickets
    st.subheader("📈 Monthly Ticket Volume")

    if not monthly_trend.empty:

        month_column = "month"
        count_column = "ticket_count"

        fig = px.line(
            monthly_trend,
            x=month_column,
            y=count_column,
            markers=True,
            title="Monthly Ticket Trend"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # Priority chart
    st.subheader("⏱️ SLA Performance by Priority")

    if not sla_priority.empty:

        priority_column = "priority"

        possible_sla_columns = [
            "overall_sla_compliance",
            "overall_compliance",
            "overall_sla_met_pct"
        ]

        found_column = None

        for column in possible_sla_columns:

            if column in sla_priority.columns:
                found_column = column
                break

        if found_column:

            fig = px.bar(
                sla_priority,
                x=priority_column,
                y=found_column,
                title="Overall SLA Compliance by Priority",
                text_auto=True
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    # City chart
    st.subheader("🏙️ Top Cities by Ticket Volume")

    if not city_analysis.empty:

        fig = px.bar(
            city_analysis.head(10),
            x="city",
            y="ticket_count",
            title="Top 10 Cities"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )


# =========================================================
# SLA ANALYTICS
# =========================================================

elif section == "SLA Analytics":

    st.header("⏱️ SLA Analytics")

    st.subheader("SLA by Priority")

    if not sla_priority.empty:

        st.dataframe(
            sla_priority,
            use_container_width=True,
            hide_index=True
        )

        if "priority" in sla_priority.columns:

            numeric_columns = sla_priority.select_dtypes(
                include="number"
            ).columns.tolist()

            metric_options = [
                c for c in numeric_columns
                if c != "ticket_count"
            ]

            if metric_options:

                selected_metric = st.selectbox(
                    "Select SLA Metric",
                    metric_options
                )

                fig = px.bar(
                    sla_priority,
                    x="priority",
                    y=selected_metric,
                    title=f"{selected_metric} by Priority"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

    st.subheader("SLA by Category")

    if not sla_category.empty:

        st.dataframe(
            sla_category,
            use_container_width=True,
            hide_index=True
        )

        numeric_columns = sla_category.select_dtypes(
            include="number"
        ).columns.tolist()

        metric_options = [
            c for c in numeric_columns
            if c != "ticket_count"
        ]

        if metric_options:

            selected_metric = st.selectbox(
                "Category SLA Metric",
                metric_options,
                key="category_metric"
            )

            fig = px.bar(
                sla_category.sort_values(selected_metric),
                x=selected_metric,
                y="category",
                orientation="h",
                title=f"{selected_metric} by Category"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    st.subheader("🚨 SLA Breached Tickets")

    if not sla_breaches.empty:

        st.metric(
            "Breached Tickets",
            len(sla_breaches)
        )

        st.dataframe(
            sla_breaches.head(500),
            use_container_width=True
        )

        st.download_button(
            "Download SLA Breached Tickets",
            data=sla_breaches.to_csv(index=False),
            file_name="sla_breached_tickets.csv",
            mime="text/csv"
        )


# =========================================================
# TICKET TRENDS
# =========================================================

elif section == "Ticket Trends":

    st.header("📈 Ticket Trend Analysis")

    if not monthly_trend.empty:

        st.subheader("Monthly Ticket Volume")

        fig = px.line(
            monthly_trend,
            x="month",
            y="ticket_count",
            markers=True
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.dataframe(
            monthly_trend,
            use_container_width=True,
            hide_index=True
        )

    if not daily_trend.empty:

        st.subheader("Daily Ticket Volume")

        fig = px.line(
            daily_trend,
            x="ticket_date",
            y="ticket_count"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.subheader("Detected Ticket Spikes")

    if not ticket_spikes.empty:

        st.dataframe(
            ticket_spikes,
            use_container_width=True,
            hide_index=True
        )


# =========================================================
# NETWORK SPIKES
# =========================================================

elif section == "Network Spikes":

    st.header("🚨 Potential Network Outage Analysis")

    st.warning(
        "These are statistical ticket-volume spikes and do not "
        "independently confirm actual network outages."
    )

    if not network_outages.empty:

        st.metric(
            "Potential Outage Days Detected",
            len(network_outages)
        )

        st.dataframe(
            network_outages,
            use_container_width=True,
            hide_index=True
        )

        if "ticket_date" in network_outages.columns:

            fig = px.bar(
                network_outages,
                x="ticket_date",
                y="network_ticket_count",
                title="Potential Network Spike Days"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    if not city_network.empty:

        st.subheader("Network Tickets by City")

        st.dataframe(
            city_network,
            use_container_width=True,
            hide_index=True
        )


# =========================================================
# TOPIC DISCOVERY
# =========================================================

elif section == "Topic Discovery":

    st.header("🔍 Topic Discovery")

    st.markdown(
        """
        Topics were discovered using TF-IDF text representations
        and KMeans clustering.
        """
    )

    if not topic_summary.empty:

        st.subheader("Topic Distribution")

        fig = px.bar(
            topic_summary.sort_values("ticket_count"),
            x="ticket_count",
            y="topic_id",
            orientation="h",
            text="ticket_count",
            title="Ticket Count per Topic"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.subheader("Topic Summary")

        st.dataframe(
            topic_summary,
            use_container_width=True,
            hide_index=True
        )

    if not tickets_topics.empty:

        st.subheader("Explore Tickets by Topic")

        if "topic_id" in tickets_topics.columns:

            selected_topic = st.selectbox(
                "Select Topic",
                sorted(
                    tickets_topics["topic_id"]
                    .dropna()
                    .unique()
                )
            )

            topic_tickets = tickets_topics[
                tickets_topics["topic_id"] == selected_topic
            ]

            st.write(
                f"Tickets in Topic {selected_topic}: "
                f"{len(topic_tickets)}"
            )

            st.dataframe(
                topic_tickets.head(100),
                use_container_width=True
            )


# =========================================================
# CITY ANALYSIS
# =========================================================

elif section == "City Analysis":

    st.header("🏙️ City Analysis")

    if not city_analysis.empty:

        st.subheader("Ticket Volume by City")

        fig = px.bar(
            city_analysis.sort_values("ticket_count"),
            x="ticket_count",
            y="city",
            orientation="h"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.dataframe(
            city_analysis,
            use_container_width=True,
            hide_index=True
        )

    if not city_network.empty:

        st.subheader("Network-Related Tickets by City")

        st.dataframe(
            city_network,
            use_container_width=True,
            hide_index=True
        )


# =========================================================
# TICKET EXPLORER
# =========================================================

elif section == "Ticket Explorer":

    st.header("🎟️ Ticket Explorer")

    response = requests.get("http://127.0.0.1:8000/tickets", timeout=30)

    if response.status_code == 200:
        ticket_data = response.json()["tickets"]
    else:
        st.error("Unable to fetch tickets from API.")
        ticket_data = []    

    ticket_data = pd.DataFrame(ticket_data)

    if not ticket_data.empty:

        st.write(
            "Search, filter, and explore ticket records."
        )

        search_text = st.text_input(
            "Search tickets"
        )

        filtered_data = ticket_data.copy()

        if search_text:

            mask = filtered_data.astype(str).apply(
                lambda row: row.str.contains(
                    search_text,
                case=False
            ).any(),
            axis=1
            )

            filtered_data = filtered_data[mask]

        st.write(
            f"Records found: {len(filtered_data):,}"
        )

        st.dataframe(
            filtered_data.head(1000),
            use_container_width=True
        )

        st.download_button(
            "Download Filtered Tickets",
            data=filtered_data.to_csv(index=False),
            file_name="filtered_tickets.csv",
            mime="text/csv"
        )

    else:

        st.error(
            "Ticket data file could not be loaded."
        )


# =========================================================
# FOOTER
# =========================================================

st.divider()

st.caption(
    "Customer Support Ticket Intelligence | "
    "Airwave Fibernet | NLP Analytics Dashboard"
)
