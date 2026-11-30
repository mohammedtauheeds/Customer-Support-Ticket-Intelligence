import re


class PIIMasker:
    """
    Masks personally identifiable information (PII)
    such as phone numbers and email addresses.
    """

    def __init__(self):
        self.email_pattern = re.compile(
            r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
        )

        self.phone_pattern = re.compile(
            r"(?<!\w)(?:\+?\d{1,3}[-.\s]?)?"
            r"(?:\d{10}|\d{5}[-.\s]\d{5})"
            r"(?!\w)"
        )

    def mask_email(self, text):
        """Mask email addresses."""
        if not isinstance(text, str):
            return text

        return self.email_pattern.sub("[EMAIL]", text)

    def mask_phone(self, text):
        """Mask phone numbers."""
        if not isinstance(text, str):
            return text

        return self.phone_pattern.sub("[PHONE]", text)

    def mask_pii(self, text):
        """Mask both email addresses and phone numbers."""
        if not isinstance(text, str):
            return text

        text = self.mask_email(text)
        text = self.mask_phone(text)

        return text


# =========================================================
# TESTING
# =========================================================

if __name__ == "__main__":

    masker = PIIMasker()

    sample_tickets = [
        "Call me at 9876543210.",
        "My email is customer@gmail.com",
        "Phone: +91 9876543210 and email test@yahoo.com",
        "Please contact 98765-43210 urgently.",
        "Internet is not working in my home."
    ]

    print("=" * 60)
    print("PII MASKING TEST")
    print("=" * 60)

    for ticket in sample_tickets:

        masked_ticket = masker.mask_pii(ticket)

        print("\nOriginal:")
        print(ticket)

        print("Masked:")
        print(masked_ticket)

    print("\nPII Masking test completed!")