from flask import (
    Flask,
    jsonify,
    render_template,
    redirect,
    request,
    abort
)
from routes.assistant import assistant
from routes.dashboard import analytics

from flask_login import current_user, login_required
from sqlalchemy import text

from config import Config
from extensions import db, login_manager

from models.user import User
from models.scan import Scan

from routes.auth import auth
from routes.scanner import scanner


app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
login_manager.init_app(app)


# Register API blueprints

app.register_blueprint(
    auth,
    url_prefix="/api/auth"
)

app.register_blueprint(
    scanner,
    url_prefix="/api"
)
app.register_blueprint(analytics)
app.register_blueprint(assistant)

# User authentication

@login_manager.user_loader
def load_user(user_id):

    try:
        return db.session.get(User, int(user_id))
    except (ValueError, TypeError):
        return None


@login_manager.unauthorized_handler
def unauthorized():

    if request.path.startswith("/api/"):

        return jsonify({
            "error": "Please log in first"
        }), 401

    return redirect("/login")


# Homepage

@app.route("/")
def home():

    return render_template("index.html")


# Login page

@app.route("/login")
def login_page():

    if current_user.is_authenticated:
        return redirect("/dashboard")

    return render_template("login.html")


# Registration page

@app.route("/register")
def register_page():

    if current_user.is_authenticated:
        return redirect("/dashboard")

    return render_template("register.html")


# Dashboard

@app.route("/dashboard")
@login_required
def dashboard():

    user_scans = Scan.query.filter_by(
        user_id=current_user.id
    )

    total_scans = user_scans.count()

    high_risk = user_scans.filter(
        Scan.risk_level.in_(["High", "Critical"])
    ).count()

    medium_risk = user_scans.filter_by(
        risk_level="Medium"
    ).count()

    low_risk = user_scans.filter_by(
        risk_level="Low"
    ).count()

    recent_scans = user_scans.order_by(
        Scan.created_at.desc()
    ).limit(5).all()

    return render_template(
        "dashboard.html",
        total_scans=total_scans,
        high_risk=high_risk,
        medium_risk=medium_risk,
        low_risk=low_risk,
        recent_scans=recent_scans
    )


# Fraud scanner page

@app.route("/scanner")
@login_required
def scanner_page():

    return render_template("scanner.html")


# Scan history page

@app.route("/history")
@login_required
def history_page():

    user_scans = Scan.query.filter_by(
        user_id=current_user.id
    )

    total_scans = user_scans.count()

    high_risk = user_scans.filter(
        Scan.risk_level.in_(["High", "Critical"])
    ).count()

    medium_risk = user_scans.filter_by(
        risk_level="Medium"
    ).count()

    low_risk = user_scans.filter_by(
        risk_level="Low"
    ).count()

    selected_risk = request.args.get("risk", "")

    selected_type = request.args.get("type", "")

    page = max(
        1,
        request.args.get("page", 1, type=int)
    )

    query = user_scans

    if selected_risk in [
        "Critical", "High", "Medium", "Low"
    ]:

        query = query.filter_by(
            risk_level=selected_risk
        )

    if selected_type in [
        "message", "sms", "email", "url"
    ]:

        query = query.filter_by(
            input_type=selected_type
        )

    pagination = query.order_by(
        Scan.created_at.desc(),
        Scan.id.desc()
    ).paginate(
        page=page,
        per_page=10,
        error_out=False
    )

    return render_template(
        "history.html",
        pagination=pagination,
        total_scans=total_scans,
        high_risk=high_risk,
        medium_risk=medium_risk,
        low_risk=low_risk,
        selected_risk=selected_risk,
        selected_type=selected_type
    )


# Individual fraud report

@app.route("/results/<int:scan_id>")
@login_required
def report_page(scan_id):

    scan = Scan.query.filter_by(
        id=scan_id,
        user_id=current_user.id
    ).first()

    if not scan:
        abort(404)

    return render_template(
        "results.html",
        scan=scan
    )


# Backend and database health check

@app.route("/api/health")
def health():

    try:

        db.session.execute(text("SELECT 1"))

        return jsonify({
            "backend": "Running",
            "database": "Connected",
            "status": "Healthy"
        })

    except Exception:

        db.session.rollback()

        app.logger.exception(
            "Database connection failed"
        )

        return jsonify({
            "backend": "Running",
            "database": "Connection failed",
            "status": "Unhealthy"
        }), 500


# Start Flask server

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )