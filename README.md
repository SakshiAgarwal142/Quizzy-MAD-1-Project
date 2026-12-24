# 🎯 Quizzy — Multi-User Quiz Master

> A full-stack, role-based online quiz and exam-preparation platform built with Flask.

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.1-000000?logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Database-07405E?logo=sqlite&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/ORM-SQLAlchemy-D71F00)
![Status](https://img.shields.io/badge/status-complete-success)

Quizzy is a dynamic, **multi-user** exam-preparation web application. An **admin** builds a structured question bank (*Subjects → Chapters → Quizzes → Questions*), while **users** register, attempt quizzes, and track their performance through a personal analytics dashboard.

> 📚 Developed as the **Modern Application Development – I (MAD-1)** project for the **IIT Madras BS in Data Science** program.

<p align="center">
  <img src="static/images/Quizzy_Greeting.gif" alt="Quizzy preview" width="620">
</p>

---

## ✨ Key Features

### 👩‍💼 Admin
- Secure admin login with **role-based access control**
- Full **CRUD** management of **Subjects, Chapters, Quizzes & Questions**
- View and manage all registered **users**
- Platform-wide **analytics** and summary charts

### 🧑‍🎓 User
- Self-registration & secure login (hashed passwords + session auth)
- Browse subjects/chapters and **attempt quizzes**
- **Instant scoring** and result tracking after each attempt
- Personal **dashboard & analytics** to visualise progress over time
- **Search** across subjects and quizzes

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, **Flask 3.1** |
| Auth & Sessions | Flask-Login, Werkzeug password hashing |
| Database / ORM | SQLite, Flask-SQLAlchemy, Flask-Migrate (Alembic) |
| Forms & Validation | Flask-WTF, WTForms |
| Frontend | Jinja2 templates, HTML5, CSS3, Bootstrap |
| Deployment | Gunicorn |

---

## 🗂️ Data Model

```
User (role: admin / user)
Subject ──< Chapter ──< Quiz ──< Question
User ──< Score >── Quiz
```

- **Role-based** users (admin / user) with securely hashed credentials
- **Subject → Chapter → Quiz → Question** content hierarchy
- **Score** records linking each user to their quiz attempts

---

## 📁 Project Structure

```
Quizzy-MAD-1-Project/
├── app.py                  # Application entry point
├── application/
│   ├── config.py           # App configuration
│   ├── database.py         # Database initialisation
│   ├── models.py           # SQLAlchemy models (User, Subject, Chapter, Quiz, Score)
│   ├── forms.py            # WTForms definitions
│   ├── routes.py           # Routes / controllers
│   └── init_db.py          # Seed / initialise database
├── templates/              # Jinja2 templates (main, macros, partials, errors)
├── static/                 # CSS & images
├── instance/               # SQLite database
└── requirements.txt
```

---

## 🚀 Getting Started

```bash
# 1. Clone the repository
git clone https://github.com/SakshiAgarwal142/Quizzy-MAD-1-Project.git
cd Quizzy-MAD-1-Project

# 2. Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate          # macOS/Linux: source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. (Optional) Re-initialise the database — a pre-built SQLite DB is already included
python application/init_db.py

# 5. Run the application
python app.py
```

Then open **http://127.0.0.1:5000** in your browser.

---

## 📄 Project Report

A detailed report covering the design, database schema, and implementation is included in the repository:
**`Quizzy - MAD I Project - Sakshi Agarwal.pdf`**

---

## 👤 Author

**Sakshi Agarwal** — IIT Madras BS in Data Science
GitHub: [@SakshiAgarwal142](https://github.com/SakshiAgarwal142)
