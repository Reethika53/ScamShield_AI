import re


def redact_sensitive_content(content):

    if not isinstance(content, str):
        raise ValueError("Content must be a string")

    patterns = [

        # Email addresses
        (
            r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
            "[EMAIL REDACTED]"
        ),

        # OTP, PIN and password values
        (
            r"(?i)\b(otp|upi\s*pin|pin|password|passcode)"
            r"\s*[:=]?\s*(?:is\s+)?([A-Za-z0-9@#$!%&*_-]{4,})",
            r"\1 [REDACTED]"
        ),

        # Potential card and account numbers
        (
            r"(?<!\d)(?:\d[ -]?){12,19}(?!\d)",
            "[NUMBER REDACTED]"
        ),

        # Indian mobile numbers
        (
            r"(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)",
            "[PHONE REDACTED]"
        ),

        # Sensitive URL parameters
        (
            r"(?i)([?&](?:token|key|password|secret|otp|"
            r"session|api_key)=)[^&#\s]+",
            r"\1[REDACTED]"
        )

    ]

    redacted_content = content

    for pattern, replacement in patterns:

        redacted_content = re.sub(
            pattern,
            replacement,
            redacted_content
        )

    return redacted_content