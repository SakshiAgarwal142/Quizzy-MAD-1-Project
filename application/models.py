from flask_login import UserMixin  # type: ignore
from application.database import db
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash # type: ignore
from sqlalchemy import Enum, CheckConstraint,func # type: ignore


# User Model
class User(UserMixin, db.Model):
    __tablename__ = 'user'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    role = db.Column(db.String(50), nullable=False, default="user")
   
    password_hash = db.Column(db.String(255), nullable=False)  
    full_name = db.Column(db.String(120), nullable=False)
    qualification = db.Column(db.String(120), nullable=True)
    dob = db.Column(db.Date, nullable=True)
    
  

    scores = db.relationship('Score', backref='user', lazy='joined', cascade="all, delete-orphan")
    
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())

    def set_password(self, password: str):
       self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
      return bool(self.password_hash) and check_password_hash(self.password_hash, password)

    def get_id(self):
        return str(self.id)
    
    def is_active(self):
        return True
    
    def is_authenticated(self):
        return True
    
    def is_anonymous(self):
        return False


        

    def serialize(self):
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "role": self.role,
            "full_name": self.full_name,
            "dob": self.dob.strftime('%Y-%m-%d') if self.dob else "Not Provided",
            "qualification": self.qualification if self.qualification else "Not Provided",

        }
    
    @property
    def is_admin(self):
      return self.role == 'admin'

    


# Subject Model
class Subject(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text, nullable=False, server_default="No Description")

    # aspirant_id = db.Column(db.Integer, db.ForeignKey('aspirant.id'), nullable=False)

    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    updated_at = db.Column(db.DateTime, default=db.func.current_timestamp(), onupdate=db.func.current_timestamp())
    
    

    chapters = db.relationship('Chapter', backref='subject', lazy='joined', cascade="all, delete-orphan")

    def __repr__(self):
        return f'<Subject {self.name}>'

    def serialize(self):
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description if self.description else "No Description",
            "chapters": [chapter.serialize() for chapter in self.chapters],
            "created_at": self.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            "updated_at": self.updated_at.strftime('%Y-%m-%d %H:%M:%S')
        }

# Chapter Model
class Chapter(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    
     
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    updated_at = db.Column(db.DateTime, default=db.func.current_timestamp(), onupdate=db.func.current_timestamp())

    num_quizzes = db.Column(db.Integer, default=0)
    subject_id = db.Column(db.Integer, db.ForeignKey('subject.id'), nullable=False)
    quizzes = db.relationship('Quiz', backref='chapter', lazy='select', cascade="all, delete-orphan")
    
    @property
    def num_quizzes(self):
        return Quiz.query.filter_by(chapter_id=self.id).count()
    def __repr__(self):
        return f'<Chapter {self.name} - Subject ID: {self.subject_id} - Quizzes: {self.num_quizzes}>'

    def serialize(self):
        return {
            "id": self.id,
            "name": self.name,
            "num_quizzes": self.num_quizzes,
            "subject_id": self.subject_id,
            "created_at": self.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            "updated_at": self.updated_at.strftime('%Y-%m-%d %H:%M:%S')
        }

# Quiz Model
class Quiz(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    chapter_id = db.Column(db.Integer, db.ForeignKey('chapter.id'), nullable=False)
    date_of_quiz = db.Column(db.DateTime, nullable=False, default=db.func.current_timestamp())
    time_duration = db.Column(db.Integer, nullable=False)  
    

    total_marks = db.Column(db.Integer, nullable=True, default=100)  # 🔹 NEW FIELD
    difficulty_level = db.Column(Enum("Easy", "Medium", "Hard", name="difficulty_levels"),
                             nullable=False, default="Medium")
    __table_args__ = (CheckConstraint(difficulty_level.in_(['Easy', 'Medium', 'Hard']), name="check_difficulty"),)

    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    updated_at = db.Column(db.DateTime, default=db.func.current_timestamp(), onupdate=db.func.current_timestamp())

    questions = db.relationship('Question', backref='quiz', lazy='dynamic', cascade="all, delete-orphan")
    scores = db.relationship('Score', backref='quiz', lazy='joined', cascade="all, delete-orphan")

    def __repr__(self):
        return f'<Quiz ID: {self.id} - Chapter ID: {self.chapter_id} - Date: {self.date_of_quiz}>'
    
    @property
    def num_questions(self):
        """Counts the number of questions dynamically."""
        return self.questions.count()  # ✅ Corrected Property
    
    @property
    def formatted_date(self):
        """Returns the quiz date in YYYY-MM-DD format or 'N/A' if missing."""
        return self.date_of_quiz.strftime('%Y-%m-%d') if self.date_of_quiz else "N/A"

   

    def serialize(self):
        return {
            "id": self.id,
            "chapter_id": self.chapter_id,
            "date_of_quiz": self.date_of_quiz.isoformat(),
            "time_duration": self.time_duration,
            "num_questions": self.num_questions,
            "total_marks": self.total_marks,
            "difficulty_level": self.difficulty_level,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }
# ✅ Question Model with Constraint on correct_option
class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey('quiz.id'), nullable=False)
    question_statement = db.Column(db.Text, nullable=False)
    
    option1 = db.Column(db.String(200), nullable=False)
    option2 = db.Column(db.String(200), nullable=False)
    option3 = db.Column(db.String(200), nullable=True)  
    option4 = db.Column(db.String(200), nullable=True)  

    correct_option = db.Column(db.Integer, nullable=False)

    __table_args__ = (
        CheckConstraint('correct_option BETWEEN 1 AND 4', name="check_correct_option"),  # ✅ Ensure valid option
    )
   
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    updated_at = db.Column(db.DateTime, default=db.func.current_timestamp(), onupdate=db.func.current_timestamp())

    def __repr__(self):
        return f'<Question ID: {self.id} - Quiz ID: {self.quiz_id}>'

    def serialize(self):
        return {
            "id": self.id,
            "quiz_id": self.quiz_id,
            "question_statement": self.question_statement,
            "options": [opt for opt in [self.option1, self.option2, self.option3, self.option4] if opt],
            "correct_option": self.correct_option,
            "created_at": self.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            "updated_at": self.updated_at.strftime('%Y-%m-%d %H:%M:%S')
        }

# ✅ QuizAttempt Model (Fixing correctness issue)
class QuizAttempt(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    quiz_id = db.Column(db.Integer, db.ForeignKey('quiz.id'), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey('question.id'), nullable=False)

    selected_option = db.Column(db.Integer, nullable=True)  # Stores selected MCQ option (1, 2, 3, or 4)
    written_answer = db.Column(db.Text, nullable=True)  # Stores written responses for subjective questions
    
    is_correct = db.Column(db.Boolean, nullable=False, default=False)  # Stores correctness of MCQ answers
    attempt_timestamp = db.Column(db.DateTime, default=db.func.current_timestamp())

    # ✅ Relationships
    user = db.relationship('User', backref='quiz_attempts', lazy='joined')
    quiz = db.relationship('Quiz', backref='quiz_attempts', lazy='joined')
    question = db.relationship('Question', backref='quiz_attempts', lazy='joined')

    def __init__(self, user_id, quiz_id, question_id, selected_option=None, written_answer=None):
        self.user_id = user_id
        self.quiz_id = quiz_id
        self.question_id = question_id
        self.selected_option = selected_option
        self.written_answer = written_answer
        self.set_correctness()  # ✅ Automatically check correctness when created

    def set_correctness(self):
        """Checks if the selected option is correct for MCQ questions."""
        question = Question.query.get(self.question_id)
        if question and self.selected_option is not None:  # ✅ Fix to prevent NoneType comparison
            self.is_correct = (self.selected_option == question.correct_option)
        else:
            self.is_correct = False  # Defaults to False for non-MCQ

    def __repr__(self):
        return f'<QuizAttempt User: {self.user_id} - Quiz: {self.quiz_id} - Question: {self.question_id} - Correct: {self.is_correct}>'

    def serialize(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "quiz_id": self.quiz_id,
            "question_id": self.question_id,
            "selected_option": self.selected_option,
            "written_answer": self.written_answer,
            "is_correct": self.is_correct,
            "attempt_timestamp": self.attempt_timestamp.isoformat() if self.attempt_timestamp else None
        }

# ✅ Score Model (Ensuring Real-Time Score Updates)
class Score(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey('quiz.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    time_stamp_of_attempt = db.Column(db.DateTime, default=db.func.current_timestamp())
    total_score = db.Column(db.Integer, nullable=False, default=0)

    def __init__(self, quiz_id, user_id):
        self.quiz_id = quiz_id
        self.user_id = user_id
        self.update_score()  # ✅ Auto-update score when created

    def update_score(self):
        """Updates total score based on correct answers in QuizAttempt."""
        quiz = Quiz.query.get(self.quiz_id)
        if not quiz:
            self.total_score = 0
            return
        
        # ✅ Fetch all correct attempts for this quiz by the user
        correct_attempts = QuizAttempt.query.filter_by(user_id=self.user_id, quiz_id=self.quiz_id, is_correct=True).count()
        
        # ✅ Assign total score based on correct answers
        self.total_score = correct_attempts  # Change this if there's a different scoring method

    def __repr__(self):
        timestamp = self.time_stamp_of_attempt.strftime('%Y-%m-%d %H:%M:%S') if self.time_stamp_of_attempt else "N/A"
        return f'<Score {self.total_score} - User ID: {self.user_id} - Quiz ID: {self.quiz_id} - Attempted: {timestamp}>'

    def serialize(self):
        return {
            "id": self.id,
            "quiz_id": self.quiz_id,
            "user_id": self.user_id,
            "time_stamp_of_attempt": self.time_stamp_of_attempt.isoformat() if self.time_stamp_of_attempt else None,
            "total_score": self.total_score
        }


