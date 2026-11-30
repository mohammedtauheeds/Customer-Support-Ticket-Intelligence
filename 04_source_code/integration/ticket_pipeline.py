import sys
import json
from pathlib import Path
from datetime import datetime

# ============================================================
# PATH SETUP
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

sys.path.insert(0, str(PROJECT_ROOT / "04_source_code"))

# ============================================================
# IMPORT EXISTING PROJECT MODULES
# ============================================================

from classification.ticket_classifier import predict_ticket
from summarization.ticket_summarizer import summarize_ticket
from text_processing.pii_masker import PIIMasker
from reply_generation.generate_reply import process_ticket


# ============================================================
# INITIALIZE PII MASKER
# ============================================================

pii_masker = PIIMasker()


# ============================================================
# MAIN TICKET PIPELINE
# ============================================================

def analyze_ticket(ticket_subject, ticket_body, city=None, channel=None, plan=None):

    print("\n" + "=" * 60)
    print("CUSTOMER SUPPORT TICKET INTELLIGENCE")
    print("=" * 60)

    # --------------------------------------------------------
    # 1. COMBINE INPUT
    # --------------------------------------------------------

    original_ticket = f"{ticket_subject}. {ticket_body}"

    # --------------------------------------------------------
    # 2. MASK PII
    # --------------------------------------------------------

    print("\n[1/6] Masking personal information...")

    masked_subject = pii_masker.mask_pii(ticket_subject)
    masked_body = pii_masker.mask_pii(ticket_body)

    masked_ticket = f"{masked_subject}. {masked_body}"

    # --------------------------------------------------------
    # 3. CATEGORY AND PRIORITY PREDICTION
    # --------------------------------------------------------

    print("[2/6] Predicting category and priority...")

    predictions = predict_ticket(
        masked_subject,
        masked_body
    )

    category = predictions["category"]
    category_confidence = predictions["category_confidence"]

    priority = predictions["priority"]
    priority_confidence = predictions["priority_confidence"]

    # --------------------------------------------------------
    # 4. SUMMARY GENERATION
    # --------------------------------------------------------

    print("[3/6] Generating ticket summary...")

    summary = summarize_ticket(masked_ticket)

    # --------------------------------------------------------
    # 5. RAG AND REPLY GENERATION
    # --------------------------------------------------------

    print("[4/6] Searching knowledge base and generating reply...")

    retrieved_knowledge, reply = process_ticket(masked_ticket)

    # --------------------------------------------------------
    # 6. SAFETY AND ALERT FLAGS
    # --------------------------------------------------------

    print("[5/6] Checking alert flags...")

    alert_flags = []

    if priority == "High":
        alert_flags.append("HIGH_PRIORITY_TICKET")

    if priority_confidence < 60:
        alert_flags.append("LOW_PRIORITY_CONFIDENCE")

    if category_confidence < 60:
        alert_flags.append("LOW_CATEGORY_CONFIDENCE")

    # --------------------------------------------------------
    # FINAL OUTPUT
    # --------------------------------------------------------

    result = {
        "ticket_analysis": {
            "subject": masked_subject,
            "body": masked_body,
            "city": city,
            "channel": channel,
            "plan": plan
        },
        "classification": {
            "category": category,
            "category_confidence": category_confidence,
            "priority": priority,
            "priority_confidence": priority_confidence
        },
        "summary": summary,
        "reply": reply,
        "retrieved_knowledge": [
            {
                "source": item["source"],
                "distance": item["distance"]
            }
            for item in retrieved_knowledge
        ],
        "alert_flags": alert_flags,
        "processed_at": datetime.now().isoformat()
    }

    print("\n[6/6] Pipeline completed!")

    print("\n" + "=" * 60)
    print("FINAL TICKET RESULT")
    print("=" * 60)

    print(json.dumps(result, indent=4, ensure_ascii=False))

    return result


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    # Billing dispute test ticket
    test_subject = "Router Wi-Fi connection issue"

    test_body = (
    "My Wi-Fi keeps disconnecting frequently. "
    "The router is connected but my devices lose connection. "
    "Please help me fix this issue."
    )

    analyze_ticket(
        ticket_subject=test_subject,
        ticket_body=test_body,
        city="Chennai",
        channel="Email",
        plan="Fiber 100 Mbps"
    )