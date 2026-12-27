import re
import logging

from services.rule_engine import analyze_rules
from services.url_analyzer import analyze_url
from services.ml_service import analyze_with_ml
from services.ai_analyzer import analyze_with_ai


logger = logging.getLogger(__name__)


def get_risk_level(score):
    if score >= 75:
        return "Critical"
    elif score >= 50:
        return "High"
    elif score >= 25:
        return "Medium"
    else:
        return "Low"


def detect_fraud(content, input_type="message", use_ai=False):
    if not isinstance(content, str) or not content.strip():
        raise ValueError("Content cannot be empty")

    content = content.strip()

    if len(content) > 5000:
        raise ValueError("Content exceeds 5000 characters")

    if input_type not in ("message", "sms", "email", "url"):
        raise ValueError("Invalid input type")

    engine_results = {}
    warning_signs = []
    recommendations = []
    unavailable_engines = []

    # 1. Rule-based detection
    rule_result = analyze_rules(content)
    engine_results["rule_engine"] = rule_result

    warning_signs.extend(rule_result["warning_signs"])

    # 2. URL analysis
    if input_type == "url":
        urls = [content]
    else:
        urls = re.findall(r"https?://[^\s<>\"']+", content)

    url_results = []

    for url in urls[:10]:
        try:
            result = analyze_url(url.rstrip(".,);"))
            url_results.append(result)
            warning_signs.extend(result["warning_signs"])
        except ValueError:
            warning_signs.append("Malformed URL detected")

    if input_type == "url" and not url_results:
        raise ValueError("Invalid URL")

    if url_results:
        engine_results["url_engine"] = url_results

    # 3. Machine learning detection
    try:
        ml_result = analyze_with_ml(content)
        engine_results["ml_engine"] = ml_result
    except Exception:
        logger.warning("ML engine unavailable")
        unavailable_engines.append("Machine Learning")

    # 4. Groq AI detection
    ai_result = None

    if use_ai:
        try:
            ai_result = analyze_with_ai(content, input_type)
            engine_results["ai_engine"] = ai_result

            warning_signs.extend(ai_result["warning_signs"])
            recommendations.extend(ai_result["recommendations"])

        except Exception:
            logger.warning("AI engine unavailable")
            unavailable_engines.append("Groq AI")

    # 5. Calculate weighted risk score
    scores = [(rule_result["risk_score"], 0.30)]

    if "ml_engine" in engine_results:
        scores.append((
            engine_results["ml_engine"]["risk_score"],
            0.20
        ))

    if ai_result:
        scores.append((ai_result["risk_score"], 0.50))

    weighted_score = sum(
        score * weight for score, weight in scores
    )

    total_weight = sum(weight for _, weight in scores)

    risk_score = round(weighted_score / total_weight)

    # Preserve strong rule-based and AI warning signals
    risk_score = max(
        risk_score,
        rule_result["risk_score"]
    )

    if ai_result:
        risk_score = max(
            risk_score,
            ai_result["risk_score"]
        )

    # Include URL risk
    if url_results:
        url_score = max(
            result["risk_score"] for result in url_results
        )

        risk_score = max(risk_score, url_score)

    risk_score = min(risk_score, 100)

    # 6. Determine fraud category
    candidates = [rule_result] + url_results

    if ai_result:
        candidates.append(ai_result)

    strongest = max(
        candidates,
        key=lambda result: result["risk_score"]
    )

    fraud_type = strongest["fraud_type"]

    if risk_score >= 25 and strongest["risk_score"] < 25:
        fraud_type = "Potential Fraud - Unclassified"

    # 7. Generate explanation
    if ai_result:
        explanation = ai_result["explanation"]
    elif warning_signs:
        explanation = (
            "Suspicious indicators were identified by "
            "the available detection engines."
        )
    else:
        explanation = (
            "No obvious warning signs were identified. "
            "This does not guarantee that the content is safe."
        )

    # 8. Add standard preventive recommendations
    recommendations.extend([
        "Never share passwords, OTPs or UPI PINs.",
        "Verify requests through official channels.",
        "Avoid clicking unverified links.",
        "Do not transfer money based on suspicious messages."
    ])

    return {
        "fraud_type": fraud_type,
        "risk_score": risk_score,
        "risk_level": get_risk_level(risk_score),
        "explanation": explanation,
        "warning_signs": list(dict.fromkeys(warning_signs)),
        "recommendations": list(dict.fromkeys(recommendations)),
        "analysis_method": "Hybrid Fraud Detection",
        "engine_results": engine_results,
        "unavailable_engines": unavailable_engines,
        "ai_enabled": use_ai
    }