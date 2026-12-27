import re


FRAUD_RULES = {
    "Phishing": {
        "keywords": [
            "verify your account",
            "account suspended",
            "update your kyc",
            "confirm your password",
            "account blocked",
            "click here immediately"
        ],
        "weight": 25
    },

    "Financial Fraud": {
        "keywords": [
            "share your otp",
            "upi pin",
            "bank details",
            "card number",
            "processing fee",
            "send money immediately"
        ],
        "weight": 30
    },

    "Lottery Scam": {
        "keywords": [
            "you have won",
            "lottery winner",
            "claim your prize",
            "lucky winner",
            "cash reward"
        ],
        "weight": 25
    },

    "Job Scam": {
        "keywords": [
            "registration fee",
            "guaranteed job",
            "earn money daily",
            "no interview required",
            "pay for training"
        ],
        "weight": 25
    },

    "Investment Scam": {
        "keywords": [
            "guaranteed returns",
            "double your money",
            "risk free investment",
            "100% profit",
            "instant returns"
        ],
        "weight": 30
    },

    "Impersonation Scam": {
        "keywords": [
            "digital arrest",
            "police custody",
            "customs officer",
            "arrest warrant",
            "legal action immediately"
        ],
        "weight": 35
    }
}


def analyze_rules(content):
    content = content.lower()

    risk_score = 0
    warning_signs = []
    detected_types = {}

    for fraud_type, rule in FRAUD_RULES.items():
        matches = []

        for keyword in rule["keywords"]:
            pattern = r"\b" + re.escape(keyword) + r"\b"

            if re.search(pattern, content):
                matches.append(keyword)
                risk_score += rule["weight"]

                warning_signs.append(
                    f"Suspicious phrase detected: {keyword}"
                )

        if matches:
            detected_types[fraud_type] = len(matches) * rule["weight"]

    risk_score = min(risk_score, 100)

    if risk_score >= 75:
        risk_level = "Critical"
    elif risk_score >= 50:
        risk_level = "High"
    elif risk_score >= 25:
        risk_level = "Medium"
    else:
        risk_level = "Low"

    fraud_type = (
        max(detected_types, key=detected_types.get)
        if detected_types
        else "No obvious fraud detected"
    )

    return {
        "fraud_type": fraud_type,
        "risk_score": risk_score,
        "risk_level": risk_level,
        "warning_signs": warning_signs,
        "analysis_method": "Rule-Based Detection"
    }