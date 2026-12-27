import re
import ipaddress
from urllib.parse import urlsplit


SHORTENERS = {
    "bit.ly",
    "tinyurl.com",
    "t.co",
    "cutt.ly",
    "is.gd",
    "shorturl.at"
}


def analyze_url(url):
    url = url.strip()

    if not url or any(char.isspace() for char in url):
        raise ValueError("Invalid URL")

    if "://" not in url:
        url = "https://" + url

    parsed = urlsplit(url)
    domain = parsed.hostname

    if parsed.scheme not in ("http", "https") or not domain:
        raise ValueError("Invalid HTTP or HTTPS URL")

    # Validate port if present
    port = parsed.port

    risk_score = 0
    warning_signs = []

    def add_warning(message, weight):
        nonlocal risk_score
        warning_signs.append(message)
        risk_score += weight

    # Check for HTTP
    if parsed.scheme == "http":
        add_warning("URL uses unencrypted HTTP", 15)

    # Check for misleading user information
    if parsed.username is not None:
        add_warning("URL contains misleading user information", 35)

    # Check for IP address instead of domain
    try:
        ipaddress.ip_address(domain)
        add_warning("URL uses an IP address instead of a domain", 30)
    except ValueError:
        pass

    # Check for URL shorteners
    if any(
        domain == shortener or domain.endswith("." + shortener)
        for shortener in SHORTENERS
    ):
        add_warning("Shortened URL hides the actual destination", 20)

    # Check suspicious domain keywords
    if re.search(
        r"(?:^|[.-])(?:verify|secure|login|update|kyc|account|banking)(?:[.-]|$)",
        domain
    ):
        add_warning("Domain contains sensitive verification keywords", 20)

    # Check suspicious URL paths
    if re.search(
        r"(?:^|/)(?:login|verify|kyc|password|update-account)(?:/|$)",
        parsed.path.lower()
    ):
        add_warning("URL contains a sensitive login or verification path", 10)

    # Check excessive subdomains
    if domain.count(".") >= 4:
        add_warning("URL contains multiple subdomains", 15)

    # Check excessive URL length
    if len(url) > 150:
        add_warning("Unusually long URL", 10)

    # Check internationalized domains
    if "xn--" in domain or not domain.isascii():
        add_warning("Domain may contain visually misleading characters", 20)

    risk_score = min(risk_score, 100)

    if risk_score >= 75:
        risk_level = "Critical"
    elif risk_score >= 50:
        risk_level = "High"
    elif risk_score >= 25:
        risk_level = "Medium"
    else:
        risk_level = "Low"

    return {
        "domain": domain,
        "fraud_type": (
            "Potential Phishing URL"
            if risk_score >= 25
            else "No obvious fraud detected"
        ),
        "risk_score": risk_score,
        "risk_level": risk_level,
        "warning_signs": warning_signs,
        "analysis_method": "URL-Based Detection"
    }