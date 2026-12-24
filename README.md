# Quizzy

Quizzy is a multi-user quiz and exam-preparation web application built with Flask
and SQLite. Administrators organise subjects, chapters, quizzes and questions,
while learners browse quizzes, attempt them against a timer, and track their
scores and progress over time. It was built for the IITM BS Modern Application
Development I project.

**Objective:** provide a single exam-preparation platform where an administrator
manages the content for several courses and users take quizzes, track their
performance, and prepare effectively, with every attempt recorded for analysis.

![Landing page](docs/screenshots/landing.png)

## Overview

The application has two roles, each with its own dashboard:

- Administrators manage the full content library (subjects, chapters, quizzes and
  questions), manage user accounts, and view system-wide analytics.
- Learners register, browse available quizzes, attempt them within a time limit,
  and review their results and performance charts.

Access is controlled with session-based login, so each role only sees the pages
and actions meant for it.

## Features

- Role-based authentication for administrators and learners.
- Subject, chapter, quiz and question management with search and filters.
- Timed quiz attempts with a live countdown and instant scoring.
- Automatic score calculation based on correct answers.
- Analytics dashboards built with Chart.js: average scores, pass and fail rates,
  top performers, subject comparison, and performance over time.
- User management for administrators, including blocking accounts.
- CSRF protection on forms and hashed passwords.

## Tech Stack

- Backend: Python, Flask
- Database: SQLite with SQLAlchemy (Flask-SQLAlchemy)
- Authentication: Flask-Login with session cookies and role checks
- Forms and security: Flask-WTF and WTForms with CSRF protection
- Frontend: Jinja2 templates, Bootstrap 5 with custom CSS, Chart.js for the
  analytics, and vanilla JavaScript for the quiz countdown timer

## Data model

The schema is defined with Flask-SQLAlchemy in `application/models.py`:

- **User** - a unique username and email, a `role` of `user` or `admin`, a hashed
  password, full name, qualification and date of birth. `is_admin` is derived
  from the role.
- **Subject** - a course area with a unique name and description; has many
  chapters.
- **Chapter** - belongs to a subject and groups quizzes; its quiz count is
  computed on demand.
- **Quiz** - belongs to a chapter, with a date, a time limit, total marks, and a
  difficulty of Easy, Medium or Hard (enforced by a check constraint); has many
  questions.
- **Question** - belongs to a quiz; stores the statement, up to four options, and
  the correct option (1 to 4, check-constrained).
- **QuizAttempt** - one answered question within an attempt: it links a user,
  quiz and question, records the selected option (or a written answer) and
  whether it was correct.
- **Score** - a user's result for a quiz, with the attempt timestamp and a total
  score computed from their correct attempts.

A subject has many chapters, a chapter has many quizzes, and a quiz has many
questions; a user has many scores and quiz attempts. Deleting a parent cascades
to its children.

## Screenshots

### Login

![Login page](docs/screenshots/login.png)

### Administrator

System analytics, content management and user management.

![Admin dashboard](docs/screenshots/admin-dashboard.png)

![Subject management](docs/screenshots/admin-subjects.png)

![Quiz management](docs/screenshots/admin-quizzes.png)

![User management](docs/screenshots/admin-users.png)

![Admin analytics](docs/screenshots/admin-analytics.png)

### Learner

Dashboard, quiz list, a timed attempt, and personal progress.

![User dashboard](docs/screenshots/user-dashboard.png)

![Browse quizzes](docs/screenshots/user-quizzes.png)

![Attempting a quiz](docs/screenshots/quiz-attempt.png)

![User analytics](docs/screenshots/user-analytics.png)

## Getting Started

### Prerequisites

- Python 3.10 or newer
- pip

### Setup and run

The project ships with a demo database that already contains sample subjects,
quizzes, questions, users and scores, so you can log in and explore straight
away after installing the dependencies.

On Windows (PowerShell):

```powershell
# 1. Create and activate a virtual environment
python -m venv venv
venv\Scripts\Activate.ps1

# 2. Install dependencies
pip install -r requirements.txt

# 3. Start the application
python app.py
```

On macOS or Linux:

```bash
# 1. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Start the application
python app.py
```

Then open http://127.0.0.1:8000 in a browser.

### Rebuilding the database

To start from a fresh database, delete `instance/database.sqlite3` and recreate
it. The application creates the schema and an admin account on first run, and the
seed script loads the sample content:

```bash
python app.py            # creates the schema and the admin account, then stop it
python seed_demo_data.py # loads demo subjects, quizzes, users and scores
```

The admin password is read from the `ADMIN_PASSWORD` environment variable when
the account is first created. Set it before the first run to choose your own:

```bash
# macOS or Linux
export ADMIN_PASSWORD="Admin@123"
# Windows PowerShell
$env:ADMIN_PASSWORD = "Admin@123"
```

## Demo Accounts

These accounts exist in the included demo database.

| Role | Email | Password |
|------|-------|----------|
| Admin | admin@localhost.com | Admin@123 |
| Learner | aarav@demo.com | User@123 |
| Learner | diya@demo.com | User@123 |
| Learner | vihaan@demo.com | User@123 |

## Roles

| Role | Capabilities |
|------|--------------|
| Administrator | Manage subjects, chapters, quizzes and questions; manage and block users; view system analytics |
| Learner | Register and log in, browse and search quizzes, attempt quizzes within the time limit, view results and personal progress |

## Project Structure

```
.
├── app.py                   # Application entry point and setup
├── application/
│   ├── config.py            # Configuration
│   ├── database.py          # SQLAlchemy instance
│   ├── models.py            # Database models
│   ├── forms.py             # WTForms form definitions
│   ├── routes.py            # All application routes
│   └── init_db.py           # Schema initialisation helper
├── seed_demo_data.py        # Loads sample data for demos
├── requirements.txt         # Python dependencies
├── instance/                # SQLite database (demo database included)
├── static/
│   ├── css/                 # Stylesheets
│   └── images/              # Images and icons
├── templates/               # Jinja2 templates (macros, partials, pages)
└── docs/                    # Project report and screenshots
```

## Notes

- The built-in Flask server is for development only. For deployment, use a
  production server such as Gunicorn (included in the requirements).
- For a real deployment, set `SECRET_KEY` and `WTF_CSRF_SECRET_KEY` through the
  environment instead of using the development defaults in `config.py`.
