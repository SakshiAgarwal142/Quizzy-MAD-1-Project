import sys
import os

# Set the correct path for the root directory of the project
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import app
from application.database import db
from application.models import User, Subject, Chapter, Quiz, Question, Score

# Initialize the database
with app.app_context():
    try:
        db.create_all()
        print("Database tables created successfully.")
    except Exception as e:
        print(f"Error creating database tables: {e}")
