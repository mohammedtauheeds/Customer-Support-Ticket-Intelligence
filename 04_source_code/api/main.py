from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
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
# AIRWAVE FAVICON
# -------------------------

@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    svg = """
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
        <defs>
            <linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
                <stop offset="0%" stop-color="#536dfe"/>
                <stop offset="100%" stop-color="#8457f5"/>
            </linearGradient>
        </defs>
        <rect width="64" height="64" rx="16" fill="#17233f"/>
        <path d="M10 35 Q20 17 30 35 T50 35"
              fill="none" stroke="url(#g)"
              stroke-width="6" stroke-linecap="round"/>
        <path d="M15 45 Q25 27 35 45 T55 45"
              fill="none" stroke="#28c5d7"
              stroke-width="4" stroke-linecap="round"/>
    </svg>
    """
    return Response(content=svg, media_type="image/svg+xml")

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
    # Ticket visibility is enforced by the authenticated Streamlit workspace.
    # Do not expose an unfiltered ticket export through the unauthenticated API.
    raise HTTPException(
        status_code=403,
        detail="Ticket listing is available only inside the authenticated staff dashboard."
    )


class StatusUpdateRequest(BaseModel):
    status: str

@app.patch("/tickets/{ticket_id}/status")
def update_ticket_status(ticket_id: int, request: StatusUpdateRequest):
    # Status changes are performed by the staff dashboard after checking team scope.
    raise HTTPException(
        status_code=403,
        detail="Update tickets through the authenticated staff dashboard."
    )
