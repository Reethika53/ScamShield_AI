from extensions import db
from datetime import datetime, timezone


class Scan(db.Model):
    __tablename__ = "scans"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    input_type = db.Column(db.String(30), nullable=False)
    input_content = db.Column(db.Text, nullable=False)
    fraud_type = db.Column(db.String(100), nullable=False)
    risk_score = db.Column(db.Integer, nullable=False)
    risk_level = db.Column(db.String(30), nullable=False)
    explanation = db.Column(db.Text)
    warning_signs = db.Column(db.JSON)
    recommendations = db.Column(db.JSON)
    analysis_method = db.Column(db.String(100))

    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc)
    )