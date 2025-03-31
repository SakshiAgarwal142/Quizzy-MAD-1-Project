import os
from flask import Flask, g  #type: ignore
from application.database import db
from flask_wtf.csrf import CSRFProtect # type: ignore
from flask_login import LoginManager , current_user #type: ignore
from application.models import User, Subject, Chapter, Quiz, Question, Score
from application.config import Config

app = Flask(__name__)
app.config.from_object('application.config.Config')
csrf = CSRFProtect(app)

db.init_app(app)


login_manager = LoginManager()
login_manager.init_app(app)  


login_manager.login_view = 'login'


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


def create_admin():
    try:
        print("Running create_admin function...")  # ✅ Add this to debug
        admin_exists = User.query.filter_by(role='admin').first()
        if not admin_exists:
            print("No admin found, creating one...") 
            admin = User(
                username='admin',
                email='admin@localhost.com',
                role='admin',
                full_name='Admin',
                qualification= None,
                dob=None
            )
            admin.set_password(os.getenv('ADMIN_PASSWORD', 'default_admin_pass'))
            db.session.add(admin)
            db.session.commit()
            print('✅ Admin user created successfully!')
        else:
                print('⚠️ Admin already exists.')
    except Exception as e:
            db.session.rollback()
            print(f"❌ Error creating admin: {e}")
    
with app.app_context():
    db.create_all()
    create_admin()

@app.before_request
def set_global_user_role():
    """Store the current user's role in g before processing the request."""
    g.user_role = current_user.role if current_user.is_authenticated else "User"

def generate_page_title(page_name):
    """Generates a dynamic title based on user role and page context."""
    base_title = "Dashboard"
    
    # Get role from Flask-Login's current_user
    role = getattr(g, "user_role", "User")
    # Determine role-specific dashboard title
    dashboard_title = "Admin Dashboard" if role.lower() == "admin" else "User Dashboard"

    # Construct the final title dynamically
    return f"{dashboard_title} - {page_name.title()}" if page_name else dashboard_title

# Register function in Jinja environment
app.jinja_env.globals.update(generate_page_title=generate_page_title)

from application.routes import *

# debug_mode = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'

# if __name__ == '__main__':
#     app.run(host='127.0.0.1', port=8000, debug=debug_mode)

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=8000, debug=True)  
    
