from app import app
from extensions import db
from models.user import User
from uuid import uuid4


def test_authentication():
    client = app.test_client()

    email = f"test_{uuid4().hex[:8]}@example.com"
    password = "Test@12345"

    try:
        # Test registration
        response = client.post("/api/auth/register", json={
            "name": "Test User",
            "email": email,
            "password": password
        })

        assert response.status_code == 201
        print("Registration successful")

        # Test duplicate registration
        response = client.post("/api/auth/register", json={
            "name": "Test User",
            "email": email,
            "password": password
        })

        assert response.status_code == 409
        print("Duplicate registration prevented")

        # Test MySQL storage
        with app.app_context():
            user = User.query.filter_by(email=email).first()

            assert user is not None
            assert user.password_hash != password
            assert user.check_password(password)

        print("MySQL storage verified")
        print("Password hashing verified")

        # Test incorrect password
        response = client.post("/api/auth/login", json={
            "email": email,
            "password": "WrongPassword"
        })

        assert response.status_code == 401
        print("Invalid login rejected")

        # Test correct login
        response = client.post("/api/auth/login", json={
            "email": email,
            "password": password
        })

        assert response.status_code == 200
        print("Login successful")

        # Test logout
        response = client.post("/api/auth/logout")

        assert response.status_code == 200
        print("Logout successful")

        # Test unauthorized access
        response = client.post("/api/auth/logout")

        assert response.status_code == 401
        print("Unauthorized access prevented")

    finally:
        # Remove temporary test account
        with app.app_context():
            user = User.query.filter_by(email=email).first()

            if user:
                db.session.delete(user)
                db.session.commit()