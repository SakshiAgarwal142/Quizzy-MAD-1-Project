import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SQLALCHEMY_DATABASE_URI = 'sqlite:///../instance/database.sqlite3'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = os.getenv('SECRET_KEY', 'kiuhytgvnsecuuuuuuuuuuuuuuuuuuuuu')
    WTF_CSRF_SECRET_KEY = os.getenv('WTF_CSRF_SECRET_KEY', 'your_csrf_secret_key')
    WTF_CSRF_ENABLED = True  # Enables CSRF protection

    SESSION_COOKIE_HTTPONLY = True  
    SESSION_COOKIE_SECURE = False
    SESSION_PERMANENT = True 
    REMEMBER_COOKIE_HTTPONLY = True

    