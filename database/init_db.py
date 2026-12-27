from app import app
from extensions import db
from models import User, Scan, Feedback
from sqlalchemy import inspect

with app.app_context():
    db.create_all()

    print("Database tables created successfully!")
    print("\nAvailable tables:")

    inspector = inspect(db.engine)

    for table in inspector.get_table_names():
        print("-", table)