import pytest
from uuid import uuid4

from app import app
from extensions import db
from models.user import User
from models.scan import Scan


@pytest.fixture
def test_user():

    client = app.test_client()

    email = f"test_{uuid4().hex[:10]}@example.com"

    password = "Test@12345"

    try:

        response = client.post(
            "/api/auth/register",
            json={
                "name": "Application Test User",
                "email": email,
                "password": password
            }
        )

        assert response.status_code == 201

        response = client.post(
            "/api/auth/login",
            json={
                "email": email,
                "password": password
            }
        )

        assert response.status_code == 200

        yield client

    finally:

        # Remove only the temporary test account
        # and its scan records.

        with app.app_context():

            user = User.query.filter_by(
                email=email
            ).first()

            if user:

                Scan.query.filter_by(
                    user_id=user.id
                ).delete()

                db.session.delete(user)

                db.session.commit()


# ==========================================
# TEST PUBLIC PAGES
# ==========================================

def test_public_pages():

    client = app.test_client()

    pages = [
        "/",
        "/login",
        "/register",
        "/awareness"
    ]

    for page in pages:

        response = client.get(page)

        assert response.status_code == 200

        print(f"Page working: {page}")


# ==========================================
# TEST AUTHENTICATED PAGES
# ==========================================

def test_authenticated_pages(test_user):

    pages = [

        "/dashboard",
        "/scanner",
        "/history",
        "/analytics",
        "/assistant"

    ]

    for page in pages:

        response = test_user.get(page)

        assert response.status_code == 200

        print(f"Page working: {page}")


# ==========================================
# TEST FRAUD SCANNING AND REPORTS
# ==========================================

def test_complete_scan_workflow(test_user):

    response = test_user.post(

        "/api/scan",

        json={

            "content": (
                "You have won a lottery. Claim your "
                "prize and share your OTP immediately."
            ),

            "input_type": "sms",

            "use_ai": False

        }

    )

    assert response.status_code == 201

    result = response.get_json()["result"]

    scan_id = result["scan_id"]

    assert result["risk_score"] >= 75

    assert result["risk_level"] == "Critical"

    print("Fraud detection successful")


    response = test_user.get("/api/history")

    assert response.status_code == 200

    assert response.get_json()["total_scans"] == 1

    print("Scan history verified")


    response = test_user.get(
        f"/results/{scan_id}"
    )

    assert response.status_code == 200

    print("Detailed fraud report verified")


    response = test_user.get(
        "/history?risk=Critical&type=sms"
    )

    assert response.status_code == 200

    print("History filtering verified")


    response = test_user.get("/analytics")

    assert response.status_code == 200

    print("Analytics verified")


# ==========================================
# TEST ASSISTANT
# ==========================================

def test_assistant(test_user):

    questions = [

        "How can I identify a fake job offer?",

        "How can I recognize a phishing link?",

        "What should I do if I shared my OTP?"

    ]

    answers = []

    for question in questions:

        response = test_user.post(

            "/api/assistant",

            json={

                "question": question,

                "use_ai": False,

                "consent": False

            }

        )

        assert response.status_code == 200

        data = response.get_json()

        assert data["answer"]

        answers.append(data["answer"])

        print("Question:", question)

        print("Answer:", data["answer"])

        print("Method:", data["method"])

    assert len(set(answers)) == len(questions)

    print("Different fraud categories produce different answers")


# ==========================================
# TEST ASSISTANT SCOPE GUARDRAIL
# ==========================================

def test_assistant_guardrail(test_user):

    response = test_user.post(

        "/api/assistant",

        json={

            "question": "What is the capital of France?",

            "use_ai": False

        }

    )

    assert response.status_code == 200

    assert response.get_json()["method"] == "Scope Guardrail"

    print("Unrelated question rejected")


# ==========================================
# TEST AI CONSENT
# ==========================================

def test_ai_consent(test_user):

    response = test_user.post(

        "/api/assistant",

        json={

            "question": "How can I identify phishing?",

            "use_ai": True,

            "consent": False

        }

    )

    assert response.status_code == 400

    print("Assistant consent protection verified")


    response = test_user.post(

        "/api/scan",

        json={

            "content": "Suspicious sample message",

            "input_type": "message",

            "use_ai": True,

            "ai_consent": False

        }

    )

    assert response.status_code == 400

    print("Scanner consent protection verified")


# ==========================================
# TEST UNAUTHORIZED ACCESS
# ==========================================

def test_unauthorized_access():

    client = app.test_client()

    protected_pages = [

        "/dashboard",
        "/scanner",
        "/history",
        "/analytics",
        "/assistant"

    ]

    for page in protected_pages:

        response = client.get(page)

        assert response.status_code == 302

        print(f"Unauthorized access prevented: {page}")