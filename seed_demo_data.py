"""Seed the database with fictional demo data for Quizzy.

Creates demo users, subjects, chapters, quizzes, questions, and a few quiz
attempts with scores so every dashboard and the analytics pages have content.

Run from the project root:  python seed_demo_data.py
"""

from datetime import datetime, date, timedelta

from app import app
from application.database import db
from application.models import (
    User, Subject, Chapter, Quiz, Question, QuizAttempt, Score,
)

DEMO_USER_PASSWORD = "User@123"


def already_seeded():
    return Subject.query.filter_by(name="Mathematics").first() is not None


def make_user(username, full_name, email, qualification, dob):
    user = User(
        username=username,
        full_name=full_name,
        email=email,
        role="user",
        qualification=qualification,
        dob=dob,
    )
    user.set_password(DEMO_USER_PASSWORD)
    db.session.add(user)
    return user


def seed():
    with app.app_context():
        if already_seeded():
            print("Demo data already present; nothing to do.")
            return

        # ----- Users -----
        users = [
            make_user("aarav", "Aarav Sharma", "aarav@demo.com",
                      "B.Sc Computer Science", date(2002, 4, 12)),
            make_user("diya", "Diya Patel", "diya@demo.com",
                      "B.Tech Electronics", date(2001, 9, 3)),
            make_user("vihaan", "Vihaan Gupta", "vihaan@demo.com",
                      "B.Sc Mathematics", date(2003, 1, 25)),
            make_user("ananya", "Ananya Nair", "ananya@demo.com",
                      "B.Com", date(2002, 7, 18)),
        ]
        db.session.commit()

        # ----- Subjects and chapters -----
        structure = {
            "Mathematics": {
                "description": "Algebra, calculus and probability fundamentals.",
                "chapters": ["Algebra", "Calculus", "Probability"],
            },
            "Physics": {
                "description": "Mechanics, optics and modern physics.",
                "chapters": ["Mechanics", "Optics"],
            },
            "Computer Science": {
                "description": "Programming, databases and networking basics.",
                "chapters": ["Python Basics", "Databases", "Networking"],
            },
        }

        chapters = {}
        for sname, info in structure.items():
            subject = Subject(name=sname, description=info["description"])
            db.session.add(subject)
            db.session.flush()
            for cname in info["chapters"]:
                chapter = Chapter(name=cname, subject_id=subject.id)
                db.session.add(chapter)
                db.session.flush()
                chapters[(sname, cname)] = chapter
        db.session.commit()

        # ----- Quizzes and questions -----
        quiz_bank = [
            {
                "chapter": ("Mathematics", "Algebra"),
                "difficulty": "Easy", "duration": 15, "marks": 30,
                "questions": [
                    ("What is the value of x if 2x + 4 = 10?",
                     ["1", "3", "5", "7"], 2),
                    ("Which of these is a quadratic equation?",
                     ["x + 2 = 0", "x^2 - 4 = 0", "3x = 9", "x/2 = 1"], 2),
                    ("The sum of roots of x^2 - 5x + 6 = 0 is?",
                     ["1", "5", "6", "-5"], 2),
                ],
            },
            {
                "chapter": ("Mathematics", "Calculus"),
                "difficulty": "Medium", "duration": 20, "marks": 40,
                "questions": [
                    ("The derivative of x^2 is?",
                     ["x", "2x", "x^2", "2"], 2),
                    ("The integral of 1/x dx is?",
                     ["ln|x| + C", "x + C", "1 + C", "x^2 + C"], 1),
                    ("The slope of a horizontal line is?",
                     ["0", "1", "Undefined", "Infinity"], 1),
                ],
            },
            {
                "chapter": ("Physics", "Mechanics"),
                "difficulty": "Medium", "duration": 20, "marks": 40,
                "questions": [
                    ("The SI unit of force is?",
                     ["Joule", "Newton", "Watt", "Pascal"], 2),
                    ("Acceleration due to gravity on Earth is about?",
                     ["9.8 m/s^2", "1.6 m/s^2", "19.6 m/s^2", "3.7 m/s^2"], 1),
                    ("Momentum is the product of mass and?",
                     ["Force", "Velocity", "Acceleration", "Energy"], 2),
                ],
            },
            {
                "chapter": ("Computer Science", "Python Basics"),
                "difficulty": "Easy", "duration": 15, "marks": 30,
                "questions": [
                    ("Which keyword defines a function in Python?",
                     ["func", "def", "function", "lambda"], 2),
                    ("What data type is the result of 3 / 2 in Python 3?",
                     ["int", "float", "str", "bool"], 2),
                    ("Which symbol starts a comment in Python?",
                     ["//", "#", "<!--", "/*"], 2),
                ],
            },
            {
                "chapter": ("Computer Science", "Databases"),
                "difficulty": "Hard", "duration": 25, "marks": 50,
                "questions": [
                    ("Which SQL clause filters rows?",
                     ["ORDER BY", "WHERE", "GROUP BY", "SELECT"], 2),
                    ("A primary key must be?",
                     ["Nullable", "Unique", "Repeated", "Optional"], 2),
                    ("Which command removes a table entirely?",
                     ["DELETE", "DROP", "TRUNCATE", "REMOVE"], 2),
                ],
            },
        ]

        quizzes = []
        base_date = datetime.now()
        for i, item in enumerate(quiz_bank):
            quiz = Quiz(
                chapter_id=chapters[item["chapter"]].id,
                date_of_quiz=base_date + timedelta(days=i + 1),
                time_duration=item["duration"],
                total_marks=item["marks"],
                difficulty_level=item["difficulty"],
            )
            db.session.add(quiz)
            db.session.flush()
            for statement, options, correct in item["questions"]:
                opts = options + [None] * (4 - len(options))
                question = Question(
                    quiz_id=quiz.id,
                    question_statement=statement,
                    option1=opts[0], option2=opts[1],
                    option3=opts[2], option4=opts[3],
                    correct_option=correct,
                )
                db.session.add(question)
            quizzes.append(quiz)
        db.session.commit()

        # ----- Attempts and scores -----
        # The first three demo users attempt the first three quizzes with
        # varying accuracy. Scores are stored as a percentage so the analytics
        # pages show realistic pass rates and averages.
        wrong_last_for = {users[1].id, users[2].id}
        for user in users[:3]:
            for quiz in quizzes[:3]:
                questions = Question.query.filter_by(quiz_id=quiz.id).all()
                correct = 0
                for index, question in enumerate(questions):
                    chosen = question.correct_option
                    miss_last = index == len(questions) - 1 and user.id in wrong_last_for
                    if miss_last:
                        chosen = 1 if question.correct_option != 1 else 2
                    attempt = QuizAttempt(
                        user_id=user.id, quiz_id=quiz.id,
                        question_id=question.id, selected_option=chosen,
                    )
                    db.session.add(attempt)
                    if attempt.is_correct:
                        correct += 1
                db.session.flush()
                score = Score(quiz_id=quiz.id, user_id=user.id)
                total_q = len(questions) or 1
                score.total_score = round(correct / total_q * 100)
                db.session.add(score)
        db.session.commit()

        print("Demo data seeded successfully.")
        print(f"  users: {User.query.count()}")
        print(f"  subjects: {Subject.query.count()}")
        print(f"  chapters: {Chapter.query.count()}")
        print(f"  quizzes: {Quiz.query.count()}")
        print(f"  questions: {Question.query.count()}")
        print(f"  scores: {Score.query.count()}")


if __name__ == "__main__":
    seed()
