from flask import Blueprint, request, jsonify, current_app
from flask_login import login_required, current_user

from extensions import db
from models.scan import Scan
from services.fraud_detector import detect_fraud


scanner = Blueprint("scanner", __name__)


# ==========================================
# FRAUD SCANNING API
# ==========================================

@scanner.route("/scan", methods=["POST"])
@login_required
def scan_content():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Invalid request data"
        }), 400

    content = data.get("content", "")
    input_type = data.get("input_type", "message")
    use_ai = data.get("use_ai", False)
    ai_consent = data.get("ai_consent", False)

    # Validate content

    if not isinstance(content, str):
        return jsonify({
            "error": "Content must be a string"
        }), 400

    content = content.strip()

    if not content:
        return jsonify({
            "error": "Please enter content to analyze"
        }), 400

    if len(content) > 5000:
        return jsonify({
            "error": "Content cannot exceed 5000 characters"
        }), 400

    # Validate input type

    allowed_types = ["message", "sms", "email", "url"]

    if input_type not in allowed_types:
        return jsonify({
            "error": "Invalid input type"
        }), 400

    # Validate AI settings

    if not isinstance(use_ai, bool):
        return jsonify({
            "error": "Invalid AI mode"
        }), 400

    if not isinstance(ai_consent, bool):
        return jsonify({
            "error": "Invalid AI consent value"
        }), 400

    # Require consent for Groq AI analysis

    if use_ai and not ai_consent:
        return jsonify({
            "error": "Consent is required for online AI analysis"
        }), 400

    try:

        # Execute hybrid fraud detection

        result = detect_fraud(
            content=content,
            input_type=input_type,
            use_ai=use_ai
        )

        # Save fraud analysis report to MySQL

        scan = Scan(
            user_id=current_user.id,
            input_type=input_type,
            input_content="[Original content not retained]",
            fraud_type=result["fraud_type"],
            risk_score=result["risk_score"],
            risk_level=result["risk_level"],
            explanation=result["explanation"],
            warning_signs=result["warning_signs"],
            recommendations=result["recommendations"],
            analysis_method=result["analysis_method"]
        )

        db.session.add(scan)
        db.session.commit()

        result["scan_id"] = scan.id

        return jsonify({
            "message": "Fraud analysis completed",
            "result": result
        }), 201

    except ValueError as error:

        db.session.rollback()

        return jsonify({
            "error": str(error)
        }), 400

    except Exception:

        db.session.rollback()

        current_app.logger.error(
            "Fraud scanning operation failed"
        )

        return jsonify({
            "error": "Unable to complete fraud analysis"
        }), 500


# ==========================================
# SERIALIZE SCAN REPORT
# ==========================================

def serialize_scan(scan):

    return {
        "id": scan.id,
        "input_type": scan.input_type,
        "input_content": scan.input_content,
        "fraud_type": scan.fraud_type,
        "risk_score": scan.risk_score,
        "risk_level": scan.risk_level,
        "explanation": scan.explanation,
        "warning_signs": scan.warning_signs,
        "recommendations": scan.recommendations,
        "analysis_method": scan.analysis_method,
        "created_at": (
            scan.created_at.isoformat()
            if scan.created_at else None
        )
    }


# ==========================================
# SCAN HISTORY API
# ==========================================

@scanner.route("/history", methods=["GET"])
@login_required
def get_history():

    try:

        scans = Scan.query.filter_by(
            user_id=current_user.id
        ).order_by(
            Scan.created_at.desc()
        ).limit(100).all()

        history = [
            serialize_scan(scan)
            for scan in scans
        ]

        return jsonify({
            "total_scans": len(history),
            "history": history
        }), 200

    except Exception:

        current_app.logger.error(
            "Unable to retrieve scan history"
        )

        return jsonify({
            "error": "Unable to retrieve scan history"
        }), 500


# ==========================================
# INDIVIDUAL SCAN REPORT API
# ==========================================

@scanner.route("/scan/<int:scan_id>", methods=["GET"])
@login_required
def get_scan_report(scan_id):

    try:

        scan = Scan.query.filter_by(
            id=scan_id,
            user_id=current_user.id
        ).first()

        if not scan:
            return jsonify({
                "error": "Scan report not found"
            }), 404

        return jsonify(
            serialize_scan(scan)
        ), 200

    except Exception:

        current_app.logger.error(
            "Unable to retrieve scan report"
        )

        return jsonify({
            "error": "Unable to retrieve scan report"
        }), 500