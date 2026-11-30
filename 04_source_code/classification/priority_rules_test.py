# ============================================================
# PRIORITY RULE ENGINE - TEST SUITE
# ============================================================

from priority_rules import detect_priority_signals


test_cases = [
    {
        "name": "Complete Internet Outage",
        "subject": "Internet not working since morning",
        "body": "My internet has been down since morning. Router shows red LOS. I restarted it 3 times. I work from home.",
        "expected": "High"
    },
    {
        "name": "Slow Speed",
        "subject": "Internet speed is slow",
        "body": "My 100 Mbps plan gives only 20 Mbps in the evening.",
        "expected": "Medium"
    },
    {
        "name": "Billing Dispute",
        "subject": "Wrong bill amount",
        "body": "I was charged twice this month. Please explain the extra charges.",
        "expected": "Low"
    },
    {
        "name": "Router Problem",
        "subject": "Router power adapter damaged",
        "body": "My router power adapter stopped working. Please help me replace it.",
        "expected": "Low"
    },
    {
        "name": "Connection Cancellation",
        "subject": "Cancel my broadband",
        "body": "I want to permanently disconnect my broadband connection next month.",
        "expected": "Low"
    },
    {
        "name": "Area-Wide Outage",
        "subject": "Internet down in my area",
        "body": "My connection is down and all my neighbours have no internet either. The whole area appears affected.",
        "expected": "High"
    },
    {
        "name": "Payment Suspension",
        "subject": "Service suspended after payment failure",
        "body": "Auto debit failed and my broadband service has been suspended. Please restore my connection.",
        "expected": "Medium"
    },
    {
        "name": "Business Internet Failure",
        "subject": "Office internet completely down",
        "body": "Our office internet is down and business operations are stopped. We cannot work.",
        "expected": "High"
    }
]


print("=" * 70)
print("PRIORITY RULE ENGINE TEST RESULTS")
print("=" * 70)

correct = 0

for i, ticket in enumerate(test_cases, start=1):

    result = detect_priority_signals(
        ticket["subject"],
        ticket["body"]
    )

    predicted = result["suggested_priority"]
    expected = ticket["expected"]

    status = "PASS" if predicted == expected else "FAIL"

    if predicted == expected:
        correct += 1

    print(f"\nTest {i}: {ticket['name']}")
    print(f"Expected : {expected}")
    print(f"Predicted: {predicted}")
    print(f"Score   : {result['severity_score']}")
    print(f"Signals : {result['signals']}")
    print(f"Status  : {status}")

accuracy = correct / len(test_cases) * 100

print("\n" + "=" * 70)
print(f"Correct Predictions: {correct}/{len(test_cases)}")
print(f"Test Accuracy: {accuracy:.2f}%")
print("=" * 70)