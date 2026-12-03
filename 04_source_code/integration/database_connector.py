import sys
from pathlib import Path

# Locate project root
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Add database folder to Python path
sys.path.insert(0, str(PROJECT_ROOT / "03_database"))

from database import create_database, save_ticket, get_all_tickets, update_ticket_status


# Initialize database
create_database()


def save_processed_ticket(ticket_input, pipeline_result):
    """
    Save customer input and AI analysis results into the database.
    """

    analysis = pipeline_result.get("ticket_analysis", {})
    classification = pipeline_result.get("classification", {})

    ticket_data = {
        "customer_name": ticket_input.get("customer_name"),
        "customer_email": ticket_input.get("customer_email"),
        "subject": analysis.get("subject"),
        "description": analysis.get("body"),
        "category": classification.get("category"),
        "priority": classification.get("priority"),
        "summary": pipeline_result.get("summary"),
        "suggested_reply": pipeline_result.get("reply"),
        "city": analysis.get("city"),
        "channel": analysis.get("channel"),
        "status": "Open"
    }

    return save_ticket(ticket_data)


def fetch_tickets():
    """
    Retrieve all saved tickets.
    """
    return get_all_tickets()


def change_status(ticket_id, status):
    """
    Update a ticket's status.
    """
    allowed_statuses = ["Open", "In Progress", "Resolved"]

    if status not in allowed_statuses:
        raise ValueError("Invalid ticket status")

    update_ticket_status(ticket_id, status)