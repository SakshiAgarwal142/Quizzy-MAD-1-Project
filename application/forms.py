from flask_wtf import FlaskForm # type: ignore
from wtforms import StringField, BooleanField, SelectField, HiddenField, DateTimeField, IntegerField,  TextAreaField, PasswordField, SubmitField, DateField # type: ignore
from wtforms.validators import DataRequired, Email, NumberRange, Length# type: ignore

class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('login')

class RegisterForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    full_name = StringField('Full Name', validators=[DataRequired()])
    dob = DateField('Date of Birth', format='%Y-%m-%d')
    qualification = StringField('Qualification')

    submit = SubmitField('register')

class LogoutForm(FlaskForm):
    submit = SubmitField('logout')    



class UserForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired(), Length(min=3, max=80)])
    email = StringField("Email", validators=[DataRequired(), Email()])
    full_name = StringField("Full Name", validators=[DataRequired()])
    qualification = StringField("Qualification")
    dob = DateField("Date of Birth", format="%Y-%m-%d")

    role = SelectField("Role", choices=[("user", "User"), ("admin", "Admin")], validators=[DataRequired()])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=6)])
    submit = SubmitField("Save")

class SubjectForm(FlaskForm):
    name = StringField('Subject Name', validators=[DataRequired(), Length(min=2, max=100)])
    description = TextAreaField('Description', validators=[DataRequired()])
    # aspirant_id = IntegerField('Aspirant ID', validators=[DataRequired()])
    submit = SubmitField('Save')

class ChapterForm(FlaskForm):
    name = StringField('Chapter Name', validators=[DataRequired(), Length(min=2, max=100)])
    # subject_id = IntegerField('Subject ID', validators=[DataRequired()])
    submit = SubmitField('Save')




# ✅ Quiz Form
class QuizForm(FlaskForm):
    # subject_id = SelectField('Subject', choices=[], coerce=int)  # ✅ Added Subject Selection
    # chapter_id = SelectField('Chapter', choices=[], coerce=int)
    date_of_quiz = DateField('Date', format='%Y-%m-%d', validators=[DataRequired()])
    time_duration = IntegerField('Time Duration (mins)', default=1, validators=[DataRequired(), NumberRange(min=1, message="Duration must be at least 1 minute")])
    total_marks = IntegerField('Total Marks', default=100, validators=[DataRequired(), NumberRange(min=1, message="Marks must be at least 1")])
    difficulty_level = SelectField('Difficulty Level', choices=[('Easy', 'Easy'), ('Medium', 'Medium'), ('Hard', 'Hard')], validators=[DataRequired()])
    # remarks = TextAreaField('Remarks', validators=[Length(max=200)])
    submit = SubmitField('Save Quiz')

# ✅ Form for Adding a Question
class QuestionForm(FlaskForm):
    quiz_id = StringField("Quiz ID", validators=[DataRequired()])
    question_statement = StringField("Question", validators=[DataRequired()])
    option1 = StringField("Option A", validators=[DataRequired()])
    option2 = StringField("Option B", validators=[DataRequired()])
    option3 = StringField("Option C")
    option4 = StringField("Option D")
    correct_option = SelectField(
    "Correct Option",
    choices=[("1", "A"), ("2", "B"), ("3", "C"), ("4", "D")],  # ✅ Ensure choices match the form
    validators=[DataRequired(message="Please select a correct answer.")]
    )
    submit = SubmitField("Save Question")


class QuizStartForm(FlaskForm):
    confirm = BooleanField('I am ready to start the quiz', validators=[DataRequired()])
    submit = SubmitField('Start Quiz')


class AttemptQuizForm(FlaskForm):
    submit = SubmitField('Submit Quiz')

















