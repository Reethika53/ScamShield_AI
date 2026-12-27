from datetime import datetime, timedelta, timezone

from flask import Blueprint, render_template, request
from flask_login import login_required, current_user
from sqlalchemy import func

from extensions import db
from models.scan import Scan


analytics = Blueprint("analytics", __name__)


@analytics.route("/analytics")
@login_required
def analytics_page():

    period = request.args.get("period", "all")

    if period not in ["all", "7", "30"]:
        period = "all"

    conditions = [
        Scan.user_id == current_user.id
    ]

    if period != "all":

        start_date = (
            datetime.now(timezone.utc)
            - timedelta(days=int(period))
        ).replace(tzinfo=None)

        conditions.append(
            Scan.created_at >= start_date
        )

    user_scans = Scan.query.filter(*conditions)

    total_scans = user_scans.count()

    critical_risk = user_scans.filter_by(
        risk_level="Critical"
    ).count()

    high_risk = user_scans.filter_by(
        risk_level="High"
    ).count()

    medium_risk = user_scans.filter_by(
        risk_level="Medium"
    ).count()

    low_risk = user_scans.filter_by(
        risk_level="Low"
    ).count()

    average_risk = db.session.query(
        func.avg(Scan.risk_score)
    ).filter(*conditions).scalar()

    average_risk = (
        round(float(average_risk), 1)
        if average_risk is not None
        else None
    )

    fraud_categories = db.session.query(
        Scan.fraud_type,
        func.count(Scan.id)
    ).filter(
        *conditions
    ).group_by(
        Scan.fraud_type
    ).order_by(
        func.count(Scan.id).desc()
    ).all()

    content_types = db.session.query(
        Scan.input_type,
        func.count(Scan.id)
    ).filter(
        *conditions
    ).group_by(
        Scan.input_type
    ).order_by(
        func.count(Scan.id).desc()
    ).all()

    return render_template(
        "analytics.html",
        total_scans=total_scans,
        critical_risk=critical_risk,
        high_risk=high_risk,
        medium_risk=medium_risk,
        low_risk=low_risk,
        average_risk=average_risk,
        fraud_categories=fraud_categories,
        content_types=content_types,
        period=period
    )