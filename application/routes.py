
from copy import error
from sqlite3 import IntegrityError
from app import app, generate_page_title
from application.forms import AttemptQuizForm, QuizForm, QuestionForm, ChapterForm, QuizStartForm, RegisterForm, LoginForm, LogoutForm, SubjectForm, UserForm
from application.models import *
from application.database import db
from sqlalchemy import func  # type: ignore
from datetime import datetime, date

from flask import redirect, render_template, request, url_for, flash # type: ignore
from flask_login import login_user, login_required, logout_user, current_user # type: ignore


@app.route('/')
def index():
    if current_user.is_authenticated: 
        return render_template('main/dashboard.html', username=current_user.username, user_role=current_user.role, form=LogoutForm())
    return render_template('macros/index.html')

@app.route('/reset-admin-password')
def reset_admin_password():
    admin_user = User.query.filter_by(role='admin').first()
    if admin_user:
        admin_user.password_hash = generate_password_hash("ADMIN@402")  # ✅ Correct field
        db.session.commit()
        return "✅ Admin password reset successfully! You can now log in."
    return "❌ Admin user not found!"

@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()
    errors = {}

    
    if form.validate_on_submit():  # ✅ Use WTForms validation
        username = form.username.data.strip()
        email = form.email.data.strip()
        password = form.password.data.strip()
        full_name = form.full_name.data.strip()
        dob = form.dob.data if form.dob.data else None 
        qualification = form.qualification.data.strip()
      



        # Validation
        if User.query.filter_by(username=username).first():
            errors['username'] = "⚠️ Username already taken. Try a different one."
        if User.query.filter_by(email=email).first():
            errors['email'] = "⚠️ Email already registered. Try logging in."
        if len(password) < 6:
            errors['password'] = "❌ Password must be at least 6 characters long."

        if errors:
            return render_template('macros/auth.html', form=form, form_type='register', username=username, email=email, full_name=full_name, dob=dob, qualification=qualification,  errors=errors) 
        
      

        new_user = User(username=username, email=email, full_name=full_name, dob=dob, qualification=qualification,  role='user')
        new_user.set_password(password)

        db.session.add(new_user)
        db.session.commit()

        flash("✅ Registration successful! You can now log in.", "success")
        return redirect(url_for('login'))

    return render_template('macros/auth.html', form=form, form_type='register',  errors={})

@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()

    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))

    errors = {}
    email = ""

    
    if form.validate_on_submit():  # ✅ Use WTForms validation
        email = form.email.data.strip()
        password = form.password.data.strip()

        user = User.query.filter_by(email=email).first()

        if not user:
            errors['email'] = "⚠️ No account found with this email."
        elif user.role == "blocked":  # ✅ Check if the user is blocked
            flash("🚫 Your account has been blocked. Please contact admin.", "danger")
            return redirect(url_for('login'))  # Prevent login and show message    
        elif not user.check_password(password):
            errors['password'] = "❌ Incorrect password. Try again."

        if errors:
            return render_template('macros/auth.html', form=form, form_type='login', email=email, errors=errors)

        login_user(user)
        return redirect(url_for('dashboard'))
    return render_template('macros/auth.html', form=form, form_type='login', errors={})


@app.route('/logout', methods=['POST'])
@login_required
def logout():
    form = LogoutForm()
    if form.validate_on_submit():  # ✅ Ensure CSRF validation
        logout_user()
        flash("You have been logged out successfully.✅", "success")
        return redirect(url_for('index'))
    else:
        flash("CSRF token missing or invalid.", "danger")
        return redirect(url_for('dashboard'))


@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('main/dashboard.html', username=current_user.username, user_role=current_user.role, form=LogoutForm(), current_page='dashboard')



@app.route('/users', methods=['GET', 'POST'])
@login_required
def users_data():
    search_query = request.args.get('search_query', '')
    filter_by = request.args.get('filter', 'username')  # Default filter is by username
    
    # Form initialization
    form = UserForm()
    if form.validate_on_submit():
        # Create new user and add to the database
        new_user = User(
            username=form.username.data,
            email=form.email.data,
            full_name=form.full_name.data,
            qualification=form.qualification.data,
            dob=form.dob.data,
            role=form.role.data
        )
        new_user.set_password(form.password.data)
        db.session.add(new_user)
        db.session.commit()
        flash("User added successfully!", "success")
        return redirect(url_for('users_data'))  # Redirect after POST

    # Filtering based on the selected filter and search query
    if filter_by == 'username':
        users = User.query.filter(User.username.ilike(f'%{search_query}%')).all()
    elif filter_by == 'email':
        users = User.query.filter(User.email.ilike(f'%{search_query}%')).all()
    elif filter_by == 'full_name':
        users = User.query.filter(User.full_name.ilike(f'%{search_query}%')).all()
    elif filter_by == 'qualification':
        users = User.query.filter(User.qualification.ilike(f'%{search_query}%')).all()
    else:
        users = User.query.all()

    return render_template('main/users.html', users=users, form=form, search_query=search_query, filter=filter_by, current_page='User Management')

@app.route('/users/edit/<int:id>', methods=['POST'])
@login_required
def edit_user(id):
    user = User.query.get_or_404(id)

    try:
        user.username = request.form.get('username')
        user.email = request.form.get('email')
        user.full_name = request.form.get('full_name')
        user.qualification = request.form.get('qualification')
        
        # ✅ Fix: Convert the string date into a proper Python date object
        dob_str = request.form.get('dob')
        user.dob = datetime.strptime(dob_str, "%Y-%m-%d").date() if dob_str else None

        user.role = request.form.get('role')

        db.session.commit()
        flash("User updated successfully!", "success")
    
    except Exception as e:
        db.session.rollback()
        flash(f"Error updating user: {str(e)}", "danger")

    return redirect(url_for('users_data'))





@app.route('/users/delete/<int:id>', methods=['POST'])
@login_required
def delete_user(id):
    user = User.query.get_or_404(id)
    db.session.delete(user)
    db.session.commit()
    flash("User deleted successfully!", "danger")
    return redirect(url_for('users_data'))
@app.route('/users/toggle_block/<int:id>', methods=['POST'])
@login_required
def toggle_block(id):
    user = User.query.get_or_404(id)
    
    if user.role == "blocked":
        user.role = "user"  # Unblock the user
        flash("User has been unblocked!", "success")
    else:
        user.role = "blocked"  # Block the user
        flash("User has been blocked!", "warning")

    db.session.commit()
    return redirect(url_for('users_data'))

@app.route('/users/view/<int:id>', methods=['GET', 'POST'])
@login_required
def view_user(id):
    user = User.query.get_or_404(id)
    form = UserForm(obj=user)  # Pre-fill form with existing user data

    if form.validate_on_submit():
        user.username = form.username.data
        user.email = form.email.data
        user.full_name = form.full_name.data
        user.qualification = form.qualification.data
        user.dob = form.dob.data
       
        user.role = form.role.data
        db.session.commit()
        flash("User updated successfully!", "success")
        return redirect(url_for('users_data'))

    return render_template('main/user_detail.html', user=user, form=form, current_page="User Details")


@app.route('/subjects', methods=['GET', 'POST'])
def subjects():
    form = SubjectForm()
    
    # Retrieve search query and filter subjects based on it
    search_query = request.args.get('search_query', '').strip()  # Get search query from URL
    
    # Query to get subjects with optional filtering based on search query
    if search_query:
        subjects = Subject.query.filter(Subject.name.like(f'%{search_query}%')).all()
    else:
        subjects = Subject.query.all()

    chapter_by_subject = {subject.id: Chapter.query.filter_by(subject_id=subject.id).all() for subject in subjects}

    if form.validate_on_submit():
        new_subject = Subject(name=form.name.data, description=form.description.data)
        db.session.add(new_subject)
        db.session.commit()
        flash('Subject added successfully!', 'success')
        return redirect(url_for('subjects'))
    
    return render_template('main/subjects.html', subjects=subjects, chapter_by_subject=chapter_by_subject, form=form, current_page='Subject Management', search_query=search_query)


@app.route('/edit_subject/<int:id>', methods=['POST'])
def edit_subject(id):
    subject = Subject.query.get_or_404(id)
    new_name = request.form.get('name')
    new_description = request.form.get('description')  # Fetch description

    if new_name:
        subject.name = new_name
        subject.description = new_description if new_description else subject.description
        db.session.commit()
        flash('Subject updated successfully!', 'success')
    else:
        flash('Subject name cannot be empty.', 'danger')
    return redirect(url_for('subjects'))


@app.route('/delete_subject/<int:id>', methods=['POST'])
def delete_subject(id):
    subject = Subject.query.get_or_404(id)

    # Step 1: Delete related quiz attempts
    QuizAttempt.query.filter(QuizAttempt.quiz_id.in_(
        Quiz.query.with_entities(Quiz.id).filter(
            Quiz.chapter_id.in_(
                Chapter.query.with_entities(Chapter.id).filter_by(subject_id=id)
            )
        )
    )).delete(synchronize_session=False)

    QuizAttempt.query.filter(QuizAttempt.question_id.in_(
        Question.query.with_entities(Question.id).filter(
            Question.quiz_id.in_(
                Quiz.query.with_entities(Quiz.id).filter(
                    Quiz.chapter_id.in_(
                        Chapter.query.with_entities(Chapter.id).filter_by(subject_id=id)
                    )
                )
            )
        )
    )).delete(synchronize_session=False)

    # Step 2: Delete related questions
    Question.query.filter(Question.quiz_id.in_(
        Quiz.query.with_entities(Quiz.id).filter(
            Quiz.chapter_id.in_(
                Chapter.query.with_entities(Chapter.id).filter_by(subject_id=id)
            )
        )
    )).delete(synchronize_session=False)

    # Step 3: Delete related quizzes
    Quiz.query.filter(
        Quiz.chapter_id.in_(
            Chapter.query.with_entities(Chapter.id).filter_by(subject_id=id)
        )
    ).delete(synchronize_session=False)

    # Step 4: Delete related chapters
    Chapter.query.filter_by(subject_id=id).delete(synchronize_session=False)

    # Step 5: Delete the subject itself
    db.session.delete(subject)
    db.session.commit()

    flash('Subject deleted successfully!', 'success')
    return redirect(url_for('subjects'))



@app.route('/add_chapter/<int:subject_id>', methods=['POST'])
def add_chapter(subject_id):
    form = ChapterForm()
    if form.validate_on_submit():
        new_chapter = Chapter(name=form.name.data, subject_id=subject_id)
        db.session.add(new_chapter)
        db.session.commit()
        flash('Chapter added successfully!', 'success')
    return redirect(url_for('subjects'))


@app.route('/edit_chapter/<int:id>', methods=['POST'])
def edit_chapter(id):
    chapter = Chapter.query.get_or_404(id)
    new_name = request.form.get('name')
    if new_name:
        chapter.name = new_name
        db.session.commit()
        flash('Chapter updated successfully!', 'success')
    else:
        flash('Chapter name cannot be empty.', 'danger')
    return redirect(url_for('subjects'))


@app.route('/delete_chapter/<int:id>', methods=['POST'])
def delete_chapter(id):
    chapter = Chapter.query.get_or_404(id)

    # Step 1: Delete related quiz attempts
    QuizAttempt.query.filter(QuizAttempt.quiz_id.in_(
        Quiz.query.with_entities(Quiz.id).filter_by(chapter_id=id)
    )).delete(synchronize_session=False)

    QuizAttempt.query.filter(QuizAttempt.question_id.in_(
        Question.query.with_entities(Question.id).filter(
            Question.quiz_id.in_(
                Quiz.query.with_entities(Quiz.id).filter_by(chapter_id=id)
            )
        )
    )).delete(synchronize_session=False)

    # Step 2: Delete related questions
    Question.query.filter(Question.quiz_id.in_(
        Quiz.query.with_entities(Quiz.id).filter_by(chapter_id=id)
    )).delete(synchronize_session=False)

    # Step 3: Delete related quizzes
    Quiz.query.filter_by(chapter_id=id).delete(synchronize_session=False)

    # Step 4: Delete the chapter itself
    db.session.delete(chapter)
    db.session.commit()

    flash('Chapter deleted successfully!', 'success')
    return redirect(url_for('subjects'))



@app.route('/quizzes', methods=['GET', 'POST'])
def quizzes():
    form = QuizForm()
    chapters = Chapter.query.all()
    quizzes = Quiz.query.all()

    # Filter logic
    filter_value = request.args.get('filter', 'chapter')  # Default to 'chapter' if not selected
    search_query = request.args.get('search_query', '')

    # Search and Filter quizzes based on filter and search query
    if filter_value == 'difficulty':
        quizzes = [quiz for quiz in quizzes if quiz.difficulty_level and search_query.lower() in quiz.difficulty_level.lower()]
    elif filter_value == 'chapter':
        quizzes = [quiz for quiz in quizzes if quiz.chapter and search_query.lower() in quiz.chapter.name.lower()]
    elif filter_value == 'subject':
        quizzes = [quiz for quiz in quizzes if quiz.subject and search_query.lower() in quiz.subject.name.lower()]
    
    

    # Organize quizzes by chapter ID
    quizzes_by_chapter = {chapter.id: [] for chapter in chapters}
    for quiz in quizzes:
        quizzes_by_chapter.setdefault(quiz.chapter_id, []).append(quiz)

    if form.validate_on_submit():
        try:
            new_quiz = Quiz(
                chapter_id=form.chapter_id.data,
                date_of_quiz=form.date_of_quiz.data,
                time_duration=form.time_duration.data,
                remarks=form.remarks.data,
                total_marks=form.total_marks.data,
                difficulty_level=form.difficulty_level.data
            )
            db.session.add(new_quiz)
            db.session.commit()
            flash('Quiz added successfully!', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error: {str(e)}', 'danger')

        return redirect(url_for('quizzes'))

    return render_template(
        'main/quizzes.html',
        form=form,
        quizzes=quizzes,
        chapters=chapters,
        quizzes_by_chapter=quizzes_by_chapter,
        filter=filter_value,
        search_query=search_query,
        current_page='Quiz Management'
    )





@app.route('/edit_quiz/<int:id>', methods=['POST'])
def edit_quiz(id):
    quiz = Quiz.query.get_or_404(id)
    chapter_id = request.form.get('chapter_id')

    if not chapter_id:
        flash('Error: Chapter is required!', 'danger')
        return redirect(url_for('quizzes'))

    try:
        quiz.chapter_id = chapter_id  # Ensure this is a valid chapter_id
        quiz.date_of_quiz = datetime.strptime(request.form.get('date_of_quiz'), '%Y-%m-%d').date()
        quiz.time_duration = request.form.get('time_duration')
        quiz.remarks = request.form.get('remarks')
        quiz.total_marks = request.form.get('total_marks')
        quiz.difficulty_level = request.form.get('difficulty_level')

        db.session.commit()
        flash('Quiz updated successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error: {str(e)}', 'danger')

    return redirect(url_for('quizzes'))




@app.route('/delete_quiz/<int:id>', methods=['POST'])
def delete_quiz(id):
    quiz = Quiz.query.get_or_404(id)
    
    try:
        # Step 1: Delete related quiz attempts
        QuizAttempt.query.filter_by(quiz_id=id).delete(synchronize_session=False)
        QuizAttempt.query.filter(QuizAttempt.question_id.in_(
            Question.query.with_entities(Question.id).filter_by(quiz_id=id)
        )).delete(synchronize_session=False)

        # Step 2: Delete related questions
        Question.query.filter_by(quiz_id=id).delete(synchronize_session=False)

        # Step 3: Delete the quiz itself
        db.session.delete(quiz)
        db.session.commit()

        flash('Quiz deleted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error: {str(e)}', 'danger')

    return redirect(url_for('quizzes'))



@app.route('/add_quiz/<int:chapter_id>', methods=['POST'])
def add_quiz(chapter_id):
    form = QuizForm(request.form)  # ✅ Ensure form gets request data

    if form.validate():
        try:
            new_quiz = Quiz(
                chapter_id=chapter_id,
                date_of_quiz=form.date_of_quiz.data,
                time_duration=form.time_duration.data,
                
                total_marks=form.total_marks.data,
                difficulty_level=form.difficulty_level.data
            )
            db.session.add(new_quiz)
            db.session.commit()
            flash('Quiz added successfully!', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error: {str(e)}', 'danger')
    else:
        flash('Error adding quiz. Please check inputs.', 'danger')
        print("Form errors:", form.errors)  # ✅ Debugging logs

    return redirect(url_for('quizzes'))


@app.route('/questions', methods=['GET', 'POST'])
def questions():
    form = QuestionForm()
    quizzes = Quiz.query.all()  # Fetch all quizzes

    search_query = request.args.get('search_query', '')  # Get search query from URL
    filter_option = request.args.get('filter', 'subject')  # Get filter option from URL

    # Base query for fetching questions
    questions_query = Question.query

    # Apply search filters based on user input
    if search_query:
        if filter_option == 'subject':
            questions_query = questions_query.filter(Question.quiz.has(Quiz.subject.ilike(f'%{search_query}%')))
        elif filter_option == 'chapter':
            questions_query = questions_query.filter(Question.quiz.has(Quiz.chapter.ilike(f'%{search_query}%')))
        elif filter_option == 'difficulty':
            questions_query = questions_query.filter(Question.difficulty.ilike(f'%{search_query}%'))

    questions = Question.query.all()  # Fetch all questions
     
    
    # ✅ Group questions by quiz_id
    questions_grouped = {}
    for question in questions:
        questions_grouped.setdefault(question.quiz_id, []).append(question)

    if request.method == "POST":
        if form.validate_on_submit():
            try:
                quiz_id = form.quiz_id.data
                question_statement = form.question_statement.data
                option1 = form.option1.data
                option2 = form.option2.data
                option3 = form.option3.data or None
                option4 = form.option4.data or None
                correct_option = request.form.get("correct_option")  # Get value from the form

                if not correct_option or correct_option not in ["1", "2", "3", "4"]:
                    flash("Invalid correct option. Please select a valid answer.", "danger")
                    return redirect(url_for("questions"))  # Redirect back to form

                correct_option = int(correct_option)

                # ✅ Ensure quiz_id exists
                if not Quiz.query.get(quiz_id):
                    flash("Invalid Quiz ID. Please select a valid quiz.", "danger")
                    return redirect(url_for("questions"))

                # ✅ Save to database
                new_question = Question(
                    quiz_id=quiz_id,
                    question_statement=question_statement,
                    option1=option1,
                    option2=option2,
                    option3=option3,
                    option4=option4,
                    correct_option=correct_option
                )
                db.session.add(new_question)
                db.session.commit()
                
                flash('✅ Question added successfully!', 'success')
                return redirect(url_for('questions'))

            except IntegrityError:
                db.session.rollback()
                flash('❌ Database integrity error. Please check your inputs.', 'danger')

            except Exception as e:
                flash(f"❌ Unexpected error: {str(e)}", "danger")

        else:
            print("❌ Form validation failed. Errors:", form.errors)  # Debugging line
            flash("❌ Form validation failed. Please check your inputs.", "danger")


    return render_template('main/questions.html', questions_grouped=questions_grouped, form=form, quizzes=quizzes, search_query=search_query, filter=filter_option)





@app.route('/edit_question/<int:question_id>', methods=['GET', 'POST'])
def edit_question(question_id):
    question = Question.query.get_or_404(question_id)
    form = QuestionForm(obj=question)

    if form.validate_on_submit():
        question.quiz_id = form.quiz_id.data
        question.question_statement = form.question_statement.data
        question.option1 = form.option1.data
        question.option2 = form.option2.data
        question.option3 = form.option3.data or None
        question.option4 = form.option4.data or None
        question.correct_option = int(form.correct_option.data)

        db.session.commit()
        flash('Question updated successfully!', 'success')
        return redirect(url_for('questions'))

    return render_template('main/questions.html', form=form, question=question)




@app.route('/delete_question/<int:question_id>', methods=['POST'])
def delete_question(question_id):
    question = Question.query.get_or_404(question_id)

    # Delete related quiz attempts first
    QuizAttempt.query.filter_by(question_id=question_id).delete()

    db.session.delete(question)
    db.session.commit()  # ✅ Ensure changes are saved

    flash('Question deleted successfully!', 'danger')
    return redirect(url_for('questions'))



@app.route('/user/quizzes')
@login_required
def user_quizzes():
    form = QuizStartForm()
    user_id = current_user.id

    attempted_quiz_ids = db.session.query(Score.quiz_id).filter_by(user_id=user_id).all()
    attempted_quiz_ids = [quiz_id for (quiz_id,) in attempted_quiz_ids]  # Extract IDs

    # ✅ Fetch upcoming quizzes that are ACTIVE and NOT attempted
    upcoming_quizzes = Quiz.query.filter(
        Quiz.date_of_quiz >= datetime.utcnow(),
        Quiz.is_active.is_(True),
        ~Quiz.id.in_(attempted_quiz_ids)  # Exclude attempted quizzes
    ).all()

    return render_template('main/quizzes.html', quizzes=upcoming_quizzes, form=form, current_pages='Quiz Management')


@app.route('/quiz/<int:quiz_id>/view')
@login_required
def view_quiz(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    return render_template('main/quizzes.html', quiz=quiz, view_mode=True)



@app.route('/start_quiz/<int:quiz_id>', methods=['GET', 'POST'])
@login_required
def start_quiz(quiz_id):
    user_id = current_user.id
    quiz = Quiz.query.get_or_404(quiz_id)
    form = QuizStartForm()

    # ✅ Prevent multiple attempts
    existing_score = Score.query.filter_by(user_id=user_id, quiz_id=quiz_id).first()
    if existing_score:
        flash("You have already attempted this quiz. You cannot start it again.", "warning")
        return redirect(url_for('attempted_quizzes'))

    # ✅ Handle form submission
    if form.validate_on_submit():  
        flash("Quiz started successfully!", "success")
        return redirect(url_for('attempt_quiz', quiz_id=quiz.id))

    # ✅ Handle quiz cancellation
    if request.method == 'POST' and 'cancel' in request.form:
        flash("Quiz start cancelled.", "info")
        return redirect(url_for('user_quizzes'))

    # ✅ Fetch only upcoming quizzes
    quizzes = Quiz.query.filter(Quiz.date_of_quiz >= datetime.today()).all()
    
    return render_template('main/attempt_quiz.html', quiz=quiz, form=form, start_mode=True, quizzes=quizzes, current_page='Quiz Challenge')



@app.route('/submit_quiz', methods=['POST'])
@login_required
def submit_quiz():
    print(f"Form Data Received: {request.form}")  # Debugging

    quiz_id = request.form.get('quiz_id')
    user_id = current_user.id

    if not quiz_id:
        flash("Error: quiz_id is missing!", "danger")
        return redirect(url_for('user_quizzes'))  

    try:
        quiz_id = int(quiz_id)
    except ValueError:
        flash("Invalid quiz ID.", "danger")
        return redirect(url_for('user_quizzes'))

    # ✅ Prevent Multiple Submissions
    existing_score = Score.query.filter_by(user_id=user_id, quiz_id=quiz_id).first()
    if existing_score:
        flash("You have already attempted this quiz.", "warning")
        return redirect(url_for('attempted_quizzes'))

    total_score = 0  
    attempts = []  
    submitted = False  
    total_questions = 0  # ✅ Keep track of total questions

    for key, value in request.form.items():
        if key.startswith("question_"):  
            try:
                question_id = int(key.split("_")[1])  
                selected_option = value.strip()  
            except ValueError:
                print(f"Skipping invalid entry: {key} -> {value}")  
                continue  

            question = Question.query.get(question_id)
            if not question:
                print(f"Question not found for ID: {question_id}")  
                continue  

            total_questions += 1  # ✅ Count total questions in quiz

            if isinstance(question.correct_option, int):
                option_mapping = {'A': 1, 'B': 2, 'C': 3, 'D': 4}
                selected_option = option_mapping.get(selected_option.upper(), None)

                if selected_option is None:
                    print(f"Skipping unknown option: {value}")  
                    continue  

            is_correct = question.correct_option == selected_option

            attempt = QuizAttempt(
                user_id=user_id,
                quiz_id=quiz_id,
                question_id=question_id,
                selected_option=selected_option
            )
            attempt.set_correctness()
            attempts.append(attempt)

            if is_correct:
                total_score += 1  

            submitted = True  

    if not submitted:
        flash("No answers were submitted. Please select at least one option.", "warning")
        return redirect(url_for('user_quizzes'))  

    db.session.bulk_save_objects(attempts)
    db.session.commit()  


    score_entry = Score.query.filter_by(user_id=user_id, quiz_id=quiz_id).first()
    if not score_entry:
        score_entry = Score(quiz_id=quiz_id, user_id=user_id)
        db.session.add(score_entry)
        db.session.commit()

    score_entry.total_score = round((total_score / total_questions) * 100)  # Round to whole number
    db.session.commit()

    flash(f"Quiz submitted successfully! Your score: {int(score_entry.total_score)}%", "success")

    print(f"Final Score: {score_entry.total_score}")  

    return redirect(url_for('attempted_quizzes'))

   
@app.route('/attempted_quizzes')
@login_required
def attempted_quizzes():
    user_id = current_user.id
    form = QuizStartForm()  # Create a form instance

    # Get the search query from the URL parameters
    search_query = request.args.get('search_query', '')
    filter_type = request.args.get('filter', 'chapter')  # Default filter is 'chapter'

    # Fetch only quizzes the user has attempted
    attempted_quiz_ids = db.session.query(Score.quiz_id).filter_by(user_id=user_id).all()
    attempted_quiz_ids = [quiz_id for (quiz_id,) in attempted_quiz_ids]

    quizzes_query = Quiz.query.filter(Quiz.id.in_(attempted_quiz_ids))

    # Handle the search filter based on the filter type and query
    if filter_type == 'chapter' and search_query:
        # If search_query exists and the filter is for 'chapter', apply the search filter
        quizzes_query = quizzes_query.join(Chapter).filter(Chapter.name.ilike(f'%{search_query}%'))

    # Fetch the filtered quizzes
    quizzes = quizzes_query.all()

    # Fetch scores
    scores = {score.quiz_id: score for score in Score.query.filter_by(user_id=current_user.id).all()}

    return render_template("main/my_quizzes.html", quizzes=quizzes, scores=scores, form=form, search_query=search_query, filter=filter_type, current_page='Scorecard')


@app.route('/analytics')
@login_required
def analytics():
    user_id = current_user.id

    if current_user.role == 'admin':
        # 📌 Fetch total users
        total_users = User.query.count()

        # 📌 Fetch total quizzes created
        total_quizzes = Quiz.query.count()

        # 📌 Fetch total quiz attempts
        total_attempts = Score.query.count()

        # 📌 Calculate average score across all users
        total_scores = db.session.query(func.sum(Score.total_score)).scalar() or 0
        total_quiz_attempts = Score.query.count()
        average_score = round(total_scores / total_quiz_attempts, 2) if total_quiz_attempts > 0 else 0

        # 📌 Find top 5 performing users
        top_users = (
            db.session.query(User.username, func.sum(Score.total_score))
            .join(Score, Score.user_id == User.id)
            .group_by(User.id)
            .order_by(func.sum(Score.total_score).desc())
            .limit(10)
            .all()
        )

        # 📊 Quiz success rate (pass/fail distribution)
        pass_count = Score.query.filter(Score.total_score >= 50).count()
        fail_count = Score.query.filter(Score.total_score < 50).count()

        quiz_success_rate = {
            "pass": pass_count,
            "fail": fail_count
        }
         # 📊 User Growth Over Time
        user_growth = (
            db.session.query(func.date(User.created_at), func.count(User.id))
            .group_by(func.date(User.created_at))
            .order_by(func.date(User.created_at).asc())
            .all()
        )

       
        return render_template(
            "main/analytics.html",
            total_users=total_users,
            total_quizzes=total_quizzes,
            total_attempts=total_attempts,
            average_score=average_score,
            top_users=top_users,
            quiz_success_rate=quiz_success_rate,
            user_growth=user_growth,
            current_page='Analytics',
            form=LogoutForm()
        )

    else:
            # ✅ Fetch Total Quiz Attempts
        total_attempts = Score.query.filter_by(user_id=user_id).count()

        # ✅ Calculate User's Average Score Percentage
        total_scores = db.session.query(func.sum(Score.total_score)).filter_by(user_id=user_id).scalar() or 0
        total_quizzes = Score.query.filter_by(user_id=user_id).count()
        average_score = round(total_scores / total_quizzes, 2) if total_quizzes > 0 else 0

        # ✅ Fetch Highest Performing Subject
        highest_subject = (
            db.session.query(Subject.name, func.avg(Score.total_score))
            .join(Quiz, Quiz.id == Score.quiz_id)
            .join(Chapter, Chapter.id == Quiz.chapter_id)
            .join(Subject, Subject.id == Chapter.subject_id)
            .filter(Score.user_id == user_id)
            .group_by(Subject.id)
            .order_by(func.avg(Score.total_score).desc())
            .first()
        )
        highest_subject_name = highest_subject[0] if highest_subject else "N/A"

  
        # 📌 Most attempted quiz
        most_attempted_quiz = (
            db.session.query(Quiz.id, func.count(Score.id))
            .join(Score, Score.quiz_id == Quiz.id)
            .filter(Score.user_id == user_id)
            .group_by(Quiz.id)
            .order_by(func.count(Score.id).desc())
            .first()
        )

        # 📌 Highest scoring quiz
        highest_scoring_quiz = (
            db.session.query(Quiz.id, func.max(Score.total_score))
            .join(Score, Score.quiz_id == Quiz.id)
            .filter(Score.user_id == user_id)
            .group_by(Quiz.id)
            .order_by(func.max(Score.total_score).desc())
            .first()
        )

        # 📌 Total number of quiz questions attempted
        total_questions = (
            db.session.query(func.count(Question.id))
            .join(Quiz, Quiz.id == Question.quiz_id)
            .join(Score, Score.quiz_id == Quiz.id)
            .filter(Score.user_id == user_id)
            .scalar()
        ) or 0
        # 📊 Subject-wise top scorers
        subject_top_scorers = (
            db.session.query(User.username, Subject.name, func.max(Score.total_score))
            .join(Score, Score.user_id == User.id)
            .join(Quiz, Quiz.id == Score.quiz_id)
            .join(Chapter, Chapter.id == Quiz.chapter_id)
            .join(Subject, Subject.id == Chapter.subject_id)
            .group_by(User.username, Subject.name)
            .order_by(func.max(Score.total_score).desc())
            .limit(5)
            .all()
        )
        
        # 📊 Quiz success rate (pass/fail distribution)
        pass_count = Score.query.filter(Score.total_score >= 50).count()
        fail_count = Score.query.filter(Score.total_score < 50).count()

        quiz_success_rate = {
            "pass": pass_count,
            "fail": fail_count
        }

          # ✅ Fetch Quiz Performance Over Time
        quiz_performance = (
            db.session.query(Quiz.date_of_quiz, Score.total_score)
            .join(Score, Score.quiz_id == Quiz.id)
            .filter(Score.user_id == user_id)
            .order_by(Quiz.date_of_quiz.asc())
            .all()
        )

         # ✅ Fetch Subject Comparison
        subject_comparison = (
            db.session.query(Subject.name, func.avg(Score.total_score))
            .join(Quiz, Quiz.id == Score.quiz_id)
            .join(Chapter, Chapter.id == Quiz.chapter_id)
            .join(Subject, Subject.id == Chapter.subject_id)
            .filter(Score.user_id == user_id)
            .group_by(Subject.name)
            .order_by(func.avg(Score.total_score).desc())
            .all()
        )

        return render_template(
            "main/analytics.html",
            total_attempts=total_attempts,
            average_score=average_score,
            highest_subject=highest_subject_name,
            most_attempted_quiz=most_attempted_quiz,
            highest_scoring_quiz=highest_scoring_quiz,
            total_questions=total_questions,
            quiz_success_rate=quiz_success_rate,
            subject_top_scorers=subject_top_scorers,
            quiz_performance=quiz_performance,
            subject_comparison=subject_comparison,
            current_page='Analytics',
            form=LogoutForm()
        )
    
