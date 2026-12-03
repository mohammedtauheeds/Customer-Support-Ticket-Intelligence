from pathlib import Path
import sys
import requests
import pandas as pd
import plotly.express as px
import streamlit as st

# ============================================================
# PROJECT PATHS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SOURCE_DIR = PROJECT_ROOT / "04_source_code"

sys.path.insert(0, str(SOURCE_DIR))
sys.path.insert(0, str(PROJECT_ROOT / "03_database"))

from database import (
    create_database,
    authenticate,
    get_all_tickets,
    get_tickets_for_team,
    update_ticket_status,
    list_staff,
    add_staff,
    set_staff_active,
    change_staff_password,
    get_staff,
    verify_password,
    TEAMS,
    STATUSES,
    assign_team,
)

# ============================================================
# DATABASE INITIALIZATION
# ============================================================

create_database()

# ============================================================
# STREAMLIT CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="AIRWAVE | Support Intelligence",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# PROFESSIONAL AIRWAVE DESIGN
# ============================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@400;500;600;700;800&display=swap');

:root {
    --ink: #17233f;
    --muted: #596780;
    --blue: #536dfe;
    --violet: #8457f5;
    --cyan: #28c5d7;
    --line: #e9edf6;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background: linear-gradient(
        135deg,
        #f7f8ff,
        #f0f4ff,
        #f9f7ff
    );
    color: var(--ink);
}

.block-container {
    padding-top: 1.8rem;
    padding-bottom: 3rem;
    max-width: 1550px;
}

h1, h2, h3 {
    font-family: 'Manrope', sans-serif !important;
    color: #17233f !important;
    letter-spacing: -0.04em;
}

h1 {
    font-size: 2.3rem !important;
    font-weight: 800 !important;
}

h2 {
    font-size: 1.65rem !important;
    font-weight: 800 !important;
}

h3 {
    font-size: 1.15rem !important;
    font-weight: 750 !important;
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #101a35,
        #18284b,
        #211d49
    );
    border-right: 1px solid #29385c;
}

[data-testid="stSidebar"] * {
    color: #e9edff !important;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label {
    padding: 10px 12px;
    border-radius: 12px;
    transition: all .25s ease;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: rgba(126, 115, 255, .20);
}

/* METRIC CARDS */

div[data-testid="stMetric"] {
    background: linear-gradient(
        145deg,
        #ffffff,
        #f8f9ff
    );
    border: 1px solid #e5e9f5;
    border-radius: 20px;
    padding: 20px;
    box-shadow: 0 8px 25px rgba(45, 63, 120, .07);
    transition: all .25s ease;
}

div[data-testid="stMetric"]:hover {
    transform: translateY(-4px);
    box-shadow: 0 14px 32px rgba(76, 91, 180, .13);
}

div[data-testid="stMetricLabel"] {
    color: #8490a8;
    font-weight: 700;
}

div[data-testid="stMetricValue"] {
    color: #202d50;
    font-family: 'Manrope', sans-serif;
    font-weight: 800;
}

/* BUTTONS */

div.stButton > button,
div.stFormSubmitButton > button {
    border-radius: 12px;
    border: none;
    background: linear-gradient(
        110deg,
        #536dfe,
        #8457f5
    );
    color: white;
    font-weight: 700;
    padding: .65rem 1.15rem;
    box-shadow: 0 5px 14px rgba(83, 109, 254, .22);
    transition: all .25s ease;
}

div.stButton > button:hover,
div.stFormSubmitButton > button:hover {
    background: linear-gradient(
        110deg,
        #4059e8,
        #7042e8
    );
    color: white;
    transform: translateY(-2px);
}

/* INPUT FIELDS */

.stTextInput input,
.stTextArea textarea,
.stSelectbox div[data-baseweb="select"] {
    border-radius: 12px;
}

/* PANELS */

.panel {
    background: rgba(255, 255, 255, .92);
    border: 1px solid #e8ebf5;
    border-radius: 20px;
    padding: 23px 24px;
    box-shadow: 0 9px 28px rgba(40, 55, 105, .055);
    margin-bottom: 17px;
}

/* HERO */

.hero {
    background: linear-gradient(
        120deg,
        #111d3c,
        #293f87,
        #7048c9
    );
    color: white;
    border-radius: 25px;
    padding: 32px;
    margin-bottom: 25px;
    box-shadow: 0 15px 38px rgba(38, 52, 120, .19);
}

.hero h1 {
    color: white !important;
}

.hero p {
    color: #dce4ff;
}

/* LABELS */

.eyebrow {
    color: #6477f8;
    text-transform: uppercase;
    font-size: .73rem;
    letter-spacing: .15em;
    font-weight: 800;
}

.pill {
    display: inline-block;
    background: #eef0ff;
    color: #536dfe;
    border: 1px solid #e1e4ff;
    border-radius: 999px;
    padding: 5px 12px;
    font-size: .75rem;
    font-weight: 800;
}

/* LOGIN */

.login-wrap {
    max-width: 480px;
    margin: 5vh auto 0 auto;
    background: white;
    padding: 38px;
    border-radius: 25px;
    border: 1px solid #e8eafa;
    box-shadow: 0 20px 60px rgba(45, 55, 120, .12);
}

.small-muted {
    color: #526078 !important;
    font-size: .88rem;
    font-weight: 500;
}

/* IMPROVED LIGHT THEME TEXT VISIBILITY */

.stApp p,
.stApp label,
.stApp span,
.stApp div[data-testid="stMarkdownContainer"] {
    color: #263550;
}

.stTextInput input,
.stTextArea textarea {
    color: #17233f !important;
    background-color: #ffffff !important;
    border: 1px solid #cbd4e5 !important;
}

.stTextInput input::placeholder,
.stTextArea textarea::placeholder {
    color: #718096 !important;
    opacity: 1;
}

.stSelectbox div[data-baseweb="select"] {
    color: #17233f !important;
    background-color: #ffffff !important;
}

[data-testid="stMetricLabel"] {
    color: #526078 !important;
}

[data-testid="stMetricValue"] {
    color: #17233f !important;
}

/* TABLES */

div[data-testid="stDataFrame"] {
    border: 1px solid #e5e9f5;
    border-radius: 15px;
    overflow: hidden;
}

/* DIVIDERS */

hr {
    border-color: #e8ebf5;
}

/* RESPONSIVE */

@media (max-width: 768px) {

    .block-container {
        padding: 1rem;
    }

    h1 {
        font-size: 1.8rem !important;
    }

    .hero {
        padding: 22px;
    }

    .login-wrap {
        padding: 24px;
    }

}

</style>
""", unsafe_allow_html=True)


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def load_tickets():

    user = st.session_state.get("user", {})

    if user.get("role") == "admin":
        return get_all_tickets()

    return get_tickets_for_team(user.get("team"))


def logout():

    st.session_state.pop("user", None)
    st.rerun()


# ============================================================
# LOGIN PAGE
# ============================================================

if "user" not in st.session_state:

    left, middle, right = st.columns([1, 1.2, 1])

    with middle:

        st.markdown("""
<div style="text-align:center; padding:30px 10px 20px;">
<div style="color:#536dfe; font-size:12px; font-weight:800; letter-spacing:2px;">AIRWAVE FIBERNET · PORTAL</div>
<h1 style="color:#17233f; font-size:34px; margin-top:15px;">Welcome back.</h1>
<p style="color:#526078; font-size:14px;">Sign in with your registered Staff ID to open your workspace.</p>
</div>
""", unsafe_allow_html=True)

        with st.form("login_form"):

            staff_id = st.text_input(
                "Staff ID",
                placeholder="e.g. SLW001"
            )

            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter your password"
            )

            submit = st.form_submit_button(
                "Sign in →",
                width="stretch"
            )

        if submit:

            user = authenticate(staff_id.strip(), password)

            if user:
                st.session_state["user"] = user
                st.rerun()
            else:
                st.error("Invalid Staff ID or password.")

        st.markdown("""
<p style="text-align:center; color:#526078; font-size:12px;">Need access? Contact your system administrator.</p>
""", unsafe_allow_html=True)

    st.stop()


# ============================================================
# USER INFORMATION
# ============================================================

user = st.session_state["user"]

is_admin = user["role"] == "admin"

team_name = user.get("team") or "All departments"


# ============================================================
# SIDEBAR NAVIGATION
# ============================================================

with st.sidebar:

    st.markdown("## ✦ AIRWAVE")

    st.markdown(
        "<p style='font-size:.76rem;letter-spacing:.12em;color:#91a5c3!important'>SUPPORT INTELLIGENCE</p>",
        unsafe_allow_html=True
    )

    st.divider()

    st.markdown(f"**{user['full_name']}**")

    st.markdown(
        f"<span style='font-size:.8rem;color:#a9bad3!important'>{user['staff_id']} · {'Administrator' if is_admin else team_name}</span>",
        unsafe_allow_html=True
    )

    st.divider()

    if is_admin:

        pages = [
            "Executive Dashboard",
            "All Tickets",
            "AI Ticket Intake",
            "Analytics & Reports",
            "Staff & Teams",
            "My Profile"
        ]

    else:

        pages = [
            "My Dashboard",
            "Team Tickets",
            "AI Ticket Intake",
            "My Profile"
        ]

    page = st.radio(
        "WORKSPACE",
        pages,
        label_visibility="visible"
    )

    st.divider()

    if st.button("Sign out", width="stretch"):
        logout()

    st.markdown(
        "<p style='font-size:.72rem;color:#8194b2!important;margin-top:22px'>SECURE WORKSPACE<br>Customer Support Intelligence</p>",
        unsafe_allow_html=True
    )


# ============================================================
# LOAD TICKETS
# ============================================================

tickets = load_tickets()

df = pd.DataFrame(tickets)

if df.empty:

    df = pd.DataFrame(
        columns=[
            "id",
            "subject",
            "category",
            "priority",
            "status",
            "assigned_team",
            "city",
            "created_at"
        ]
    )
if "city" in df.columns:
    df["city"] = df["city"].fillna("Unknown").astype(str).str.strip().str.title()

# ============================================================
# MAIN HEADER
# ============================================================

title = (
    "Executive overview"
    if page == "Executive Dashboard"    else "My team workspace"
    if page == "My Dashboard"
    else page
)

description = (
    "Monitor service operations, teams and ticket performance from one place."
    if is_admin
    else f"Your workspace is scoped to {team_name}. Only tickets routed to your team are shown."
)

st.markdown(
    f"""
<div class="hero">
<div class="eyebrow" style="color:#9fc8ff">CUSTOMER SUPPORT INTELLIGENCE</div>
<h1>{title}</h1>
<p>{description}</p>
</div>
""",
    unsafe_allow_html=True
)


# ============================================================
# DASHBOARD
# ============================================================

if page in ("Executive Dashboard", "My Dashboard"):

    st.markdown(
        f"### {'Company-wide performance' if is_admin else team_name + ' performance'}"
    )

    total = len(df)

    open_count = (
        int((df["status"] == "Open").sum())
        if total else 0
    )

    progress_count = (
        int((df["status"] == "In Progress").sum())
        if total else 0
    )

    resolved_count = (
        int((df["status"] == "Resolved").sum())
        if total else 0
    )

    high_count = (
        int((df["priority"].astype(str).str.lower() == "high").sum())
        if total else 0
    )

    a, b, c, d = st.columns(4)

    a.metric("Tickets in scope", f"{total:,}")
    b.metric("Open", f"{open_count:,}")
    c.metric("In progress", f"{progress_count:,}")
    d.metric("High priority", f"{high_count:,}")

    st.markdown("")

    left, right = st.columns([1.35, 1])

    # TICKET STATUS

    with left:

        
        st.markdown("### Ticket status")

        if total:

            status_df = (
                df["status"]
                .fillna("Unknown")
                .value_counts()
                .rename_axis("Status")
                .reset_index(name="Tickets")
            )

            fig = px.pie(
                status_df,
                names="Status",
                values="Tickets",
                hole=.68,
                color_discrete_sequence=[
                    "#315efb",
                    "#29b6c5",
                    "#8a9bb5"
                ]
            )

            fig.update_layout(
                margin=dict(t=8, b=8, l=8, r=8),
                legend_title_text="",
                height=300,
                paper_bgcolor="rgba(0,0,0,0)",
                font_color="#263750"
            )

            st.plotly_chart(fig, width="stretch")

        else:

            st.info("No tickets are assigned to this workspace yet.")

        

    # PRIORITY DISTRIBUTION

    with right:

        
        st.markdown("### Priority distribution")

        if total:

            priority_df = (
                df["priority"]
                .fillna("Unclassified")
                .value_counts()
                .rename_axis("Priority")
                .reset_index(name="Tickets")
            )

            fig = px.bar(
                priority_df,
                x="Tickets",
                y="Priority",
                orientation="h",
                text="Tickets",
                color="Priority",
                color_discrete_map={
                    "High": "#e45b66",
                    "Medium": "#e9a23b",
                    "Low": "#28a68a"
                }
            )

            fig.update_layout(
                showlegend=False,
                margin=dict(t=8, b=8, l=8, r=8),
                height=300,
                paper_bgcolor="rgba(0,0,0,0)",
                font_color="#263750"
            )

            st.plotly_chart(fig, width="stretch")

        else:

            st.caption("Priority analytics will appear when tickets are available.")

        
    # TEAM WORKLOAD

    if is_admin and total:

        st.markdown("### Workload by team")

        by_team = (
            df.groupby("assigned_team", dropna=False)
            .size()
            .reset_index(name="Tickets")
            .sort_values("Tickets", ascending=False)
        )

        fig = px.bar(
            by_team,
            x="Tickets",
            y="assigned_team",
            orientation="h",
            text="Tickets",
            color_discrete_sequence=["#315efb"]
        )

        fig.update_layout(
            showlegend=False,
            height=max(300, 30 * len(by_team)),
            margin=dict(t=10, b=10)
        )

        st.plotly_chart(fig, width="stretch")

    # LATEST TICKETS

    st.markdown("### Latest tickets")

    if total:

        show_cols = [
            c for c in [
                "id",
                "external_ticket_id",
                "subject",
                "category",
                "priority",
                "status",
                "assigned_team",
                "created_at"
            ]
            if c in df.columns
        ]

        st.dataframe(
            df[show_cols].head(12),
            width="stretch",
            hide_index=True
        )

    else:

        st.info("There are no tickets in this workspace yet.")


# ============================================================
# TICKET MANAGEMENT
# ============================================================

elif page in ("All Tickets", "Team Tickets"):

    st.markdown("### Ticket queue")

    st.caption(
        "Administrators can view and route all tickets. "
        "Staff can view and update tickets assigned to their own team."
    )

    if not df.empty:

        f1, f2, f3 = st.columns([1.2, 1, 1.4])

        with f1:

            status_filter = st.selectbox(
                "Status",
                ["All"] + STATUSES
            )

        with f2:

            priority_filter = st.selectbox(
                "Priority",
                ["All", "High", "Medium", "Low"]
            )

        with f3:

            search = st.text_input(
                "Search tickets",
                placeholder="Ticket ID, subject, category..."
            )

        filtered = df.copy()

        if status_filter != "All":

            filtered = filtered[
                filtered["status"] == status_filter
            ]

        if priority_filter != "All":

            filtered = filtered[
                filtered["priority"].astype(str).str.title()
                == priority_filter
            ]

        if search:

            mask = filtered.astype(str).apply(
                lambda col: col.str.contains(
                    search,
                    case=False,
                    na=False
                )
            ).any(axis=1)

            filtered = filtered[mask]

        st.markdown(f"**{len(filtered):,} tickets found**")

        for _, row in filtered.head(300).iterrows():

            external = (
                row.get("external_ticket_id")
                or f"INT-{int(row['id']):06d}"
            )

            subject = str(
                row.get("subject") or "Untitled"
            )

            with st.expander(
                f"{external} · {subject[:90]} · {row.get('priority', '')}"
            ):

                x1, x2, x3 = st.columns(3)

                x1.write(
                    f"**Category**  \n{row.get('category', '—')}"
                )

                x2.write(
                    f"**Priority**  \n{row.get('priority', '—')}"
                )

                x3.write(
                    f"**Status**  \n{row.get('status', '—')}"
                )

                st.write(
                    f"**Assigned team:** {row.get('assigned_team', '—')}"
                )

                if row.get("customer_name"):
                    st.write(f"**Customer:** {row.get('customer_name')}")

                if row.get("customer_email"):
                    st.write(f"**Email:** {row.get('customer_email')}")

                if row.get("customer_ref"):
                    st.write(f"**Customer reference:** {row.get('customer_ref')}")

                st.write(
                    f"**City:** {row.get('city') or '—'} "
                    f"· **Channel:** {row.get('channel') or '—'}"
                )

                st.markdown("**Description**")

                st.write(
                    row.get("description") or "No description available."
                )

                if row.get("summary"):

                    st.markdown("**AI summary**")
                    st.info(row.get("summary"))

                if row.get("suggested_reply"):

                    st.markdown("**Suggested reply**")
                    st.write(row.get("suggested_reply"))

                st.markdown("---")

                c1, c2 = st.columns(2)

                current_status = (
                    row.get("status")
                    if row.get("status") in STATUSES
                    else "Open"
                )

                with c1:

                    new_status = st.selectbox(
                        "Update status",
                        STATUSES,
                        index=STATUSES.index(current_status),
                        key=f"status_{row['id']}"
                    )

                    if st.button(
                        "Save status",
                        key=f"save_{row['id']}"
                    ):

                        try:

                            update_ticket_status(
                                int(row["id"]),
                                new_status,
                                None if is_admin else user["team"]
                            )

                            st.success("Ticket status updated.")
                            st.rerun()

                        except Exception as exc:

                            st.error(str(exc))

                if is_admin:

                    with c2:

                        current_team = (
                            row.get("assigned_team")
                            if row.get("assigned_team") in TEAMS
                            else TEAMS[0]
                        )

                        new_team = st.selectbox(
                            "Route to team",
                            TEAMS,
                            index=TEAMS.index(current_team),
                            key=f"team_{row['id']}"
                        )

                        if st.button(
                            "Reassign ticket",
                            key=f"route_{row['id']}"
                        ):

                            try:

                                from database import admin_assign_ticket

                                admin_assign_ticket(
                                    int(row["id"]),
                                    new_team
                                )

                                st.success(
                                    f"Ticket routed to {new_team}."
                                )

                                st.rerun()

                            except Exception as exc:

                                st.error(str(exc))

        if len(filtered) > 300:

            st.warning(
                "Showing the first 300 matching tickets. "
                "Narrow your filters to see more."
            )

        st.download_button(
            "Export visible tickets",
            filtered.to_csv(index=False),
            file_name="support_tickets.csv",
            mime="text/csv"
        )

    else:

        st.info("No tickets match this workspace.")


# ============================================================
# AI TICKET INTAKE
# ============================================================

elif page == "AI Ticket Intake":

    st.markdown("### Intelligent ticket intake")

    st.caption(
        "Submit a complaint to the existing AI pipeline. "
        "The classifier predicts category and priority, "
        "then the ticket is routed to the matching support team."
    )

    with st.form("new_ticket", clear_on_submit=True):

        c1, c2 = st.columns(2)

        with c1:

            customer_name = st.text_input("Customer name")

            customer_email = st.text_input("Customer email")

            city = st.text_input("City")

        with c2:

            channel = st.selectbox(
                "Channel",
                ["Web App", "Email", "WhatsApp", "Phone"]
            )

            plan = st.text_input("Plan (optional)")

        subject = st.text_input("Complaint subject")

        description = st.text_area(
            "Describe the issue",
            height=150
        )

        submitted = st.form_submit_button(
            "Analyse & create ticket →"
        )

    if submitted:

        if not subject.strip() or not description.strip():

            st.error(
                "Please provide both a subject and description."
            )

        else:

            with st.spinner(
                "AI is analysing the complaint. This can take a minute..."
            ):

                try:

                    response = requests.post(
                        "http://127.0.0.1:8000/tickets",
                        json={
                            "customer_name": customer_name,
                            "customer_email": customer_email,
                            "subject": subject,
                            "description": description,
                            "city": city,
                            "channel": channel,
                            "plan": plan
                        },
                        timeout=180
                    )

                    response.raise_for_status()

                    result = response.json()

                    st.success(
                        f"Ticket created successfully · ID {result.get('ticket_id')}"
                    )

                    classification = result.get(
                        "classification", {}
                    )

                    m1, m2 = st.columns(2)

                    m1.metric(
                        "Predicted category",
                        classification.get("category", "Unknown")
                    )

                    m2.metric(
                        "Predicted priority",
                        classification.get("priority", "Unknown")
                    )

                    st.write(
                        "**Assigned team:**",
                        assign_team(classification.get("category"))
                    )

                    st.write(
                        "**AI summary:**",
                        result.get("summary", "—")
                    )

                    st.info(
                        result.get(
                            "suggested_reply",
                            "No suggested reply available."
                        )
                    )

                    st.caption(
                        "Refresh the ticket queue to see the new ticket."
                    )

                except requests.exceptions.ConnectionError:

                    st.error(
                        "The AI API is not running. "
                        "Start it using: "
                        "uvicorn api.main:app --reload --app-dir 04_source_code"
                    )

                except Exception as exc:

                    st.error(
                        f"Ticket processing failed: {exc}"
                    )


# ============================================================
# ANALYTICS AND REPORTS
# ============================================================

elif page == "Analytics & Reports":

    st.markdown("### Service performance & trends")

    st.caption(
        "Analytics are calculated from the historical ticket dataset "
        "imported into the local database and newly submitted tickets."
    )

    if df.empty:

        st.info("No ticket records are available for analytics.")

    else:

        total_rows = len(df)

        sla_limits = {
            "High": (30, 8),
            "Medium": (120, 24),
            "Low": (480, 72)
        }

        work = df.copy()

        work["priority_clean"] = (
            work["priority"].astype(str).str.title()
        )

        work["first_response_minutes"] = pd.to_numeric(
            work["first_response_minutes"],
            errors="coerce"
        )

        work["resolution_hours"] = pd.to_numeric(
            work["resolution_hours"],
            errors="coerce"
        )

        work["first_sla_limit"] = work[
            "priority_clean"
        ].map(
            {k: v[0] for k, v in sla_limits.items()}
        )

        work["resolution_sla_limit"] = work[
            "priority_clean"
        ].map(
            {k: v[1] for k, v in sla_limits.items()}
        )

        response_valid = work.dropna(
            subset=[
                "first_response_minutes",
                "first_sla_limit"
            ]
        )

        resolution_valid = work.dropna(
            subset=[
                "resolution_hours",
                "resolution_sla_limit"
            ]
        )

        response_pct = (
            (
                response_valid["first_response_minutes"]
                <= response_valid["first_sla_limit"]
            ).mean() * 100
            if len(response_valid)
            else None
        )

        resolution_pct = (
            (
                resolution_valid["resolution_hours"]
                <= resolution_valid["resolution_sla_limit"]
            ).mean() * 100
            if len(resolution_valid)
            else None
        )

        k1, k2, k3 = st.columns(3)

        k1.metric(
            "Tickets analysed",
            f"{total_rows:,}"
        )

        k2.metric(
            "First response SLA",
            f"{response_pct:.1f}%"
            if response_pct is not None else "N/A"
        )

        k3.metric(
            "Resolution SLA",
            f"{resolution_pct:.1f}%"
            if resolution_pct is not None else "N/A"
        )

        left, right = st.columns(2)

        # CATEGORY CHART

        with left:

            st.markdown("#### Complaints by category")

            cat = (
                work["category"]
                .fillna("Unclassified")
                .value_counts()
                .rename_axis("Category")
                .reset_index(name="Tickets")
            )

            fig = px.bar(
                cat.sort_values("Tickets"),
                x="Tickets",
                y="Category",
                orientation="h",
                text="Tickets",
                color_discrete_sequence=["#315efb"]
            )

            fig.update_layout(
                height=420,
                margin=dict(t=8, b=8, l=8, r=8),
                showlegend=False
            )

            st.plotly_chart(fig, width="stretch")


        # CITY CHART

        with right:


            st.markdown("#### Ticket volume by city")

            city_data = (
                work["city"]
                .fillna("Unknown")
                .replace("", "Unknown")
                .value_counts()
                .head(12)
                .rename_axis("City")
                .reset_index(name="Tickets")
            )

            fig = px.bar(
                city_data.sort_values("Tickets"),
                x="Tickets",
                y="City",
                orientation="h",
                text="Tickets",
                color_discrete_sequence=["#25a6b7"]
            )

            fig.update_layout(
                height=420,
                margin=dict(t=8, b=8, l=8, r=8),
                showlegend=False
            )

            st.plotly_chart(fig, width="stretch")

            
        # MONTHLY TREND

        st.markdown("#### Monthly ticket trend")

        if "created_at" in work:

            work["parsed_date"] = pd.to_datetime(
                work["created_at"],
                errors="coerce",
                dayfirst=True,
                format="mixed"
            )

            dated = work.dropna(
                subset=["parsed_date"]
            ).copy()

            if not dated.empty:

                dated["month"] = (
                    dated["parsed_date"]
                    .dt.to_period("M")
                    .astype(str)
                )

                monthly = (
                    dated.groupby("month")
                    .size()
                    .reset_index(name="Tickets")
                )

                fig = px.line(
                    monthly,
                    x="month",
                    y="Tickets",
                    markers=True,
                    color_discrete_sequence=["#315efb"]
                )

                fig.update_layout(
                    height=320,
                    margin=dict(t=10, b=10)
                )

                st.plotly_chart(fig, width="stretch")

            else:

                st.info(
                    "Date values could not be parsed for the trend chart."
                )

        # TEAM WORKLOAD

        st.markdown("#### Team workload")

        team_stats = (
            work.groupby("assigned_team")
            .size()
            .reset_index(name="Tickets")
            .sort_values("Tickets", ascending=False)
        )

        fig = px.bar(
            team_stats,
            x="Tickets",
            y="assigned_team",
            orientation="h",
            text="Tickets",
            color_discrete_sequence=["#315efb"]
        )

        fig.update_layout(
            height=max(300, 30 * len(team_stats)),
            margin=dict(t=8, b=8)
        )

        st.plotly_chart(fig, width="stretch")

        st.download_button(
            "Download analytics source data",
            work.to_csv(index=False),
            file_name="support_analytics_data.csv",
            mime="text/csv"
        )


# ============================================================
# STAFF AND TEAMS MANAGEMENT
# ============================================================

elif page == "Staff & Teams":

    st.markdown("### Staff directory")

    st.caption(
        "Create staff accounts and assign employees to support teams."
    )

    # CREATE STAFF ACCOUNT

    with st.expander(
        "＋ Create staff account",
        expanded=True
    ):

        with st.form("create_staff"):

            a, b = st.columns(2)

            with a:

                new_id = st.text_input(
                    "Staff ID",
                    placeholder="e.g. NET024"
                )

                full_name = st.text_input("Full name")

                role = st.selectbox(
                    "Account role",
                    ["staff", "admin"]
                )

            with b:

                temp_password = st.text_input(
                    "Temporary password",
                    type="password",
                    help="Use at least 10 characters."
                )

                team = st.selectbox(
                    "Assigned team",
                    TEAMS,
                    disabled=(role == "admin")
                )

            create = st.form_submit_button(
                "Create account"
            )

        if create:

            try:

                add_staff(
                    new_id,
                    full_name,
                    temp_password,
                    team,
                    role
                )

                st.success(
                    f"Account {new_id.strip().upper()} created successfully."
                )

                st.rerun()

            except Exception as exc:

                st.error(str(exc))

    # STAFF DIRECTORY TABLE

    st.markdown("### Registered accounts")

    staff = pd.DataFrame(list_staff())

    if not staff.empty:

        st.dataframe(
            staff,
            width="stretch",
            hide_index=True
        )

        # ACCOUNT ACCESS

        st.markdown("### Account access")

        active_staff = staff[
            staff["active"] == 1
        ]

        if not active_staff.empty:

            target = st.selectbox(
                "Select staff account",
                active_staff["staff_id"].tolist()
            )

            if target != user["staff_id"]:

                if st.button("Deactivate selected account"):

                    try:

                        set_staff_active(
                            target,
                            False
                        )

                        st.success(
                            f"Account {target} deactivated."
                        )

                        st.rerun()

                    except Exception as exc:

                        st.error(str(exc))

            else:

                st.caption(
                    "You cannot deactivate the account currently in use."
                )

        else:

            st.info("There are no active staff accounts.")

    else:

        st.info("No staff accounts are available.")


# ============================================================
# MY PROFILE
# ============================================================

elif page == "My Profile":

    st.markdown("### Account security")

    with st.container(border=True):

        st.markdown("#### ✦ Personal Information")

        st.write(f"**Name:** {user['full_name']}")

        st.write(f"**Staff ID:** {user['staff_id']}")

        st.write(
            f"**Role:** {'Administrator' if is_admin else 'Staff'}"
        )

        st.write(f"**Team:** {team_name}")

    # CHANGE PASSWORD

    st.markdown("### 🔐 Change password")

    with st.form("change_password"):

        old_password = st.text_input(
            "Current password",
            type="password"
        )

        new_password = st.text_input(
            "New password (at least 10 characters)",
            type="password"
        )

        confirm = st.text_input(
            "Confirm new password",
            type="password"
        )

        change = st.form_submit_button(
            "Update password"
        )

    if change:

        record = get_staff(user["staff_id"])

        if not record:

            st.error("Staff account could not be found.")

        elif not verify_password(
            old_password,
            record["password_hash"]
        ):

            st.error("Current password is incorrect.")

        elif len(new_password) < 10:

            st.error("New password must contain at least 10 characters.")

        elif new_password != confirm:

            st.error("New password and confirmation do not match.")

        else:

            try:

                change_staff_password(
                    user["staff_id"],
                    new_password
                )

                st.success(
                    "Password updated successfully. "
                    "Please sign out and sign in again."
                )

            except Exception as exc:

                st.error(str(exc))


# ============================================================
# FOOTER
# ============================================================

st.markdown("<hr>", unsafe_allow_html=True)

st.markdown(
    """
    <p class='small-muted' style='text-align:center'>
        AIRWAVE Fibernet · Customer Support Ticket Intelligence
        · Internal Workspace
    </p>
    """,
    unsafe_allow_html=True
)