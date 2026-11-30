from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional

from integration.ticket_pipeline import analyze_ticket
from integration.database_connector import save_processed_ticket, fetch_tickets, change_status
app = FastAPI(
    title="Customer Support Ticket Intelligence API",
    description="API for AI-powered customer support ticket processing and management",
    version="1.0.0"
)


# -------------------------
# REQUEST MODEL
# -------------------------

class TicketRequest(BaseModel):
    customer_name: Optional[str] = None
    customer_email: Optional[str] = None
    subject: str
    description: str
    city: Optional[str] = None
    channel: Optional[str] = "API"
    plan: Optional[str] = None


# -------------------------
# HOME
# -------------------------

@app.get("/")
def home():
    return {
        "message": "Customer Support Ticket Intelligence API is running",
        "status": "active"
    }


# -------------------------
# HEALTH CHECK
# -------------------------

@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


# -------------------------
# SUBMIT TICKET
# -------------------------

@app.post("/tickets")
def submit_ticket(ticket: TicketRequest):

    if not ticket.subject.strip() or not ticket.description.strip():
        raise HTTPException(
            status_code=400,
            detail="Subject and description are required."
        )

    ticket_input = {
        "customer_name": ticket.customer_name,
        "customer_email": ticket.customer_email
    }

    try:
        result = analyze_ticket(
            ticket.subject,
            ticket.description,
            city=ticket.city,
            channel=ticket.channel,
            plan=ticket.plan
        )

        ticket_id = save_processed_ticket(ticket_input, result)

        return {
            "message": "Ticket submitted successfully",
            "ticket_id": ticket_id,
            "classification": result.get("classification", {}),
            "summary": result.get("summary"),
            "suggested_reply": result.get("reply"),
            "alert_flags": result.get("alert_flags", []),
            "status": "Open"
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ticket processing failed: {str(e)}"
        )


# -------------------------
# GET ALL TICKETS
# -------------------------

@app.get("/tickets")
def get_tickets():

    tickets = fetch_tickets()

    return {
        "total": len(tickets),
        "tickets": [dict(ticket) for ticket in tickets]
    }
class StatusUpdateRequest(BaseModel):
    status: str

@app.patch("/tickets/{ticket_id}/status")
def update_ticket_status(ticket_id: int, request: StatusUpdateRequest):

    allowed_statuses = ["Open", "In Progress", "Resolved"]

    if request.status not in allowed_statuses:
        raise HTTPException(
        status_code=400,
            detail="Invalid status. Allowed: Open, In Progress, Resolved"
        )

    try:
        change_status(ticket_id, request.status)

        return {
            "message": "Ticket status updated successfully",
            "ticket_id": ticket_id,
            "status": request.status
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
