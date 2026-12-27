from uuid import uuid4

from app import app
from extensions import db
from models.user import User
from models.scan import Scan


def test_scanner_workflow():
    client = app.test_client()

    email = f"scanner_{uuid4().hex[:8]}@example.com"
    password = "Test@12345"

    try:
        # Test unauthorized scanning
        response = client.post("/api/scan", json={
            "content": "Test message"
        })

        assert response.status_code == 401
        print("Unauthorized scanning prevented")

        # Register test user
        response = client.post("/api/auth/register", json={
            "name": "Scanner Test User",
            "email": email,
            "password": password
        })

        assert response.status_code == 201
        print("Test user registered")

        # Login
        response = client.post("/api/auth/login", json={
            "email": email,
            "password": password
        })

        assert response.status_code == 200
        print("User login successful")

        # Test empty input
        response = client.post("/api/scan", json={
            "content": "",
            "input_type": "sms"
        })

        assert response.status_code == 400
        print("Empty input rejected")

        # Analyze fraudulent message
        response = client.post("/api/scan", json={
            "content": (
                "You have won a lottery. Claim your prize "
                "and share your OTP immediately."
            ),
            "input_type": "sms",
            "use_ai": False
        })

        assert response.status_code == 201

        result = response.get_json()["result"]
        scan_id = result["scan_id"]

        assert result["risk_score"] >= 75
        assert result["risk_level"] == "Critical"
        assert "ml_engine" in result["engine_results"]

        print("Hybrid fraud detection successful")
        print("Fraud type:", result["fraud_type"])
        print("Risk score:", result["risk_score"])

        # Verify database storage
        with app.app_context():
            scan = db.session.get(Scan, scan_id)

            assert scan is not None
            assert scan.risk_level == "Critical"
            assert scan.input_content == (
                "[Original content not retained]"
            )

        print("Scan stored successfully in MySQL")
        print("Original message privacy verified")

        # Verify scan history
        response = client.get("/api/history")

        assert response.status_code == 200
        assert response.get_json()["total_scans"] == 1

        print("Scan history verified")

        # Verify individual report
        response = client.get(f"/api/scan/{scan_id}")

        assert response.status_code == 200
        print("Individual scan report verified")

        # Verify logout
        response = client.post("/api/auth/logout")

        assert response.status_code == 200

        response = client.get("/api/history")

        assert response.status_code == 401
        print("Protected history access verified")

    finally:
        # Remove temporary test records
        with app.app_context():
            user = User.query.filter_by(email=email).first()

            if user:
                Scan.query.filter_by(user_id=user.id).delete()
                db.session.delete(user)
                db.session.commit()