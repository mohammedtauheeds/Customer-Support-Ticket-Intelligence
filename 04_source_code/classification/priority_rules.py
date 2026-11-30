# ============================================================
# RULE-BASED PRIORITY SEVERITY DETECTION
# ============================================================

import re


def detect_priority_signals(ticket_subject, ticket_body):
    """
    Detect urgency signals from ticket subject and body.

    Returns:
        dict containing severity score, detected signals, and suggested priority.
    """

    text = f"{ticket_subject} {ticket_body}".lower()
    signals = []
    score = 0
    # Plan change / upgrade / downgrade detection
    plan_change_patterns = [
        "upgrade plan",
        "want to upgrade",
        "downgrade request",
        "plan change",
        "change plan",
    ]

    if any(pattern in text for pattern in plan_change_patterns):
        signals.append("PLAN_CHANGE_REQUEST")
        score += 1
    # Business / Static IP detection
    business_patterns = [
        "static ip",
        "business internet",
        "business plan",
        "port forwarding",
        "office connection",
        "corporate connection",
    ]

    if any(pattern in text for pattern in business_patterns):
        signals.append("BUSINESS_SERVICE_ISSUE")
        score += 1
    # Slow speed detection
    slow_speed_patterns = [
        "slow speed",
        "slow internet",
        "internet is slow",
        "speed is slow",
        "low speed",
        "speed issue",
        "speed problem",
        "very slow",
        "buffering",
        "speed drops",
        "speed only",
        "mbps",
        "bandwidth",
        "speed below",
        "not getting promised speed",
    ]
    # Payment issue detection
    payment_patterns = [
        "payment not updated",
        "payment not reflected",
        "money debited",
        "amount debited",
        "paid but still due",
        "payment failed",
        "unable to pay",
        "upi payment",
        "auto-pay failed",
        "autopay failed",
        "auto debit failed",
        "transaction failed",
    ]

    if any(pattern in text for pattern in payment_patterns):
        signals.append("PAYMENT_ISSUE")
        score += 1

    if any(pattern in text for pattern in slow_speed_patterns):
        signals.append("SLOW_SPEED_ISSUE")
        score += 1

    # --------------------------------------------------------
    # 1. COMPLETE INTERNET OUTAGE
    # --------------------------------------------------------

    outage_patterns = [
        r"\bno internet\b",
        r"\binternet (is )?down\b",
        r"\bconnection down\b",
        r"\bcompletely? disconnected\b",
        r"\bno connection\b",
        r"\bred los\b",
        r"\blos light\b",
        r"\binternet not working\b",
    ]

    if any(re.search(pattern, text) for pattern in outage_patterns):
        signals.append("COMPLETE_OUTAGE")
        score += 3

    # --------------------------------------------------------
    # 2. BUSINESS / WORK IMPACT
    # --------------------------------------------------------

    impact_patterns = [
        r"\bwork from home\b",
        r"\bworking from home\b",
        r"\boffice internet\b",
        r"\bbusiness critical\b",
        r"\bonline class\b",
        r"\bvideo calls? (are )?(freezing|not working)\b",
    ]

    if any(re.search(pattern, text) for pattern in impact_patterns):
        signals.append("WORK_OR_BUSINESS_IMPACT")
        score += 2

    # --------------------------------------------------------
    # 3. AREA-WIDE OUTAGE
    # --------------------------------------------------------

    area_patterns = [
        r"\bneighbours?\b.*\b(no internet|connection|down)\b",
        r"\bwhole area\b",
        r"\bentire area\b",
        r"\barea outage\b",
        r"\beveryone.{0,30}(offline|disconnected|no internet)\b",
    ]

    if any(re.search(pattern, text) for pattern in area_patterns):
        signals.append("AREA_WIDE_OUTAGE")
        score += 3

    # --------------------------------------------------------
    # 4. SERVICE SUSPENSION
    # --------------------------------------------------------

    suspension_patterns = [
    r"\bservice suspended\b",
    r"\bservice is suspended\b",
    r"\bservice has been suspended\b",
    r"\binternet suspended\b",
    r"\binternet is suspended\b",
    r"\baccount suspended\b",
    r"\baccount is suspended\b",
    r"\bdisconnected due to payment\b",
    r"\bsuspended due to payment\b",
    r"\bconnection suspended\b",
    r"\bconnection is suspended\b",
    ]

    if any(re.search(pattern, text) for pattern in suspension_patterns):
        signals.append("SERVICE_SUSPENDED")
        score += 2

    # --------------------------------------------------------
    # 5. REPEATED FAILED TROUBLESHOOTING
    # --------------------------------------------------------

    troubleshooting_patterns = [
        r"\brestarted.{0,30}\b(times|time)\b",
        r"\brebooted.{0,30}\b(times|time)\b",
        r"\bstill not working\b",
        r"\bmultiple times\b",
    ]

    if any(re.search(pattern, text) for pattern in troubleshooting_patterns):
        signals.append("REPEATED_TROUBLESHOOTING")
        score += 1

    # --------------------------------------------------------
    # 6. DETERMINE RULE-BASED SEVERITY
    # --------------------------------------------------------

    if score >= 5:
        suggested_priority = "High"
    elif score >= 1:
        suggested_priority = "Medium"
    else:
        suggested_priority = "Low"

    return {
        "severity_score": score,
        "signals": signals,
        "suggested_priority": suggested_priority,
    }


# ============================================================
# MANUAL TEST
# ============================================================

if __name__ == "__main__":

    test_subject = "Internet not working since morning"

    test_body = (
        "My internet has been down since morning. "
        "The router shows a red LOS light. "
        "I restarted it 3 times. "
        "I work from home and this is urgent."
    )

    result = detect_priority_signals(test_subject, test_body)

    print("\nPriority Rule Test")
    print("-" * 40)
    print("Severity Score:", result["severity_score"])
    print("Signals:", result["signals"])
    print("Suggested Priority:", result["suggested_priority"])