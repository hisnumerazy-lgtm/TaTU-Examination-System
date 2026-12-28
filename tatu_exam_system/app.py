from flask import Flask, render_template, redirect, url_for, flash, request, jsonify, session  # pyright: ignore[reportMissingImports]
from flask_login import LoginManager, login_user, logout_user, login_required, current_user  # pyright: ignore[reportMissingImports]
from models import db, User, Course, Exam, Question, Result
from forms import LoginForm, RegisterForm, CourseForm, ExamForm, QuestionForm, UserForm
from datetime import datetime
import json
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'tatu-exam-system-secret-key-change-in-production-2024'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(app.instance_path, 'exam.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Ensure instance folder exists
os.makedirs(app.instance_path, exist_ok=True)

db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message_category = 'info'


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


def create_default_data():
    """Create default admin, sample lecturer, student, and a sample course/exam"""
    if User.query.filter_by(username='admin').first() is None:
        admin = User(
            username='admin',
            email='admin@tatu.edu.gh',
            full_name='System Administrator',
            role='admin',
            department='ICT'
        )
        admin.set_password('admin123')
        db.session.add(admin)

        lecturer = User(
            username='lecturer1',
            email='lecturer1@tatu.edu.gh',
            full_name='Dr. Kwame Mensah',
            role='lecturer',
            department='Computer Science'
        )
        lecturer.set_password('lecturer123')
        db.session.add(lecturer)

        student = User(
            username='student1',
            email='student1@tatu.edu.gh',
            full_name='Ama Serwaa',
            role='student',
            student_id='TaTU/CS/2024/001',
            department='Computer Science'
        )
        student.set_password('student123')
        db.session.add(student)

        db.session.commit()

        # Sample Course
        course = Course(
            code='CS301',
            title='Web Technologies',
            description='Introduction to modern web development technologies.',
            department='Computer Science'
        )
        db.session.add(course)
        db.session.commit()

        # Sample Exam
        exam = Exam(
            title='CS301 Mid-Semester Examination',
            description='Answer all questions. Each question carries equal marks.',
            course_id=course.id,
            creator_id=lecturer.id,
            duration_minutes=30,
            total_marks=10,
            pass_mark=40,
            is_published=True
        )
        db.session.add(exam)
        db.session.commit()

        # Sample Questions
        questions_data = [
            {
                'text': 'What does HTML stand for?',
                'a': 'Hyper Text Markup Language',
                'b': 'High Tech Modern Language',
                'c': 'Hyper Transfer Markup Language',
                'd': 'Home Tool Markup Language',
                'correct': 'A',
                'marks': 2
            },
            {
                'text': 'Which of the following is a CSS framework?',
                'a': 'Django',
                'b': 'Bootstrap',
                'c': 'Flask',
                'd': 'React',
                'correct': 'B',
                'marks': 2
            },
            {
                'text': 'What is the correct way to include an external JavaScript file?',
                'a': '<script href="script.js">',
                'b': '<script name="script.js">',
                'c': '<script src="script.js">',
                'd': '<js src="script.js">',
                'correct': 'C',
                'marks': 2
            },
            {
                'text': 'Which HTTP method is used to submit form data that can modify server state?',
                'a': 'GET',
                'b': 'POST',
                'c': 'HEAD',
                'd': 'OPTIONS',
                'correct': 'B',
                'marks': 2
            },
            {
                'text': 'What does API stand for?',
                'a': 'Application Programming Interface',
                'b': 'Advanced Programming Interface',
                'c': 'Application Process Integration',
                'd': 'Automated Program Interaction',
                'correct': 'A',
                'marks': 2
            }
        ]

        for i, q in enumerate(questions_data):
            question = Question(
                exam_id=exam.id,
                question_text=q['text'],
                option_a=q['a'],
                option_b=q['b'],
                option_c=q['c'],
                option_d=q['d'],
                correct_option=q['correct'],
                marks=q['marks'],
                order=i + 1
            )
            db.session.add(question)

        exam.total_marks = sum(q['marks'] for q in questions_data)
        db.session.commit()
        print("Default data created successfully!")


# ==================== AUTH ROUTES ====================

@app.route('/')
def index():
    if current_user.is_authenticated:
        if current_user.role == 'admin':
            return redirect(url_for('admin_dashboard'))
        elif current_user.role == 'lecturer':
            return redirect(url_for('lecturer_dashboard'))
        else:
            return redirect(url_for('student_dashboard'))
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data) and user.is_active:
            login_user(user)
            flash(f'Welcome back, {user.full_name}!', 'success')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('index'))
        else:
            flash('Invalid username or password.', 'danger')
    return render_template('login.html', form=form)


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('login'))


@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    form = RegisterForm()
    # Force role to student only
    form.role.choices = [('student', 'Student')]
    
    if form.validate_on_submit():
        if User.query.filter_by(username=form.username.data).first():
            flash('Username already exists. Please choose another one.', 'danger')
            return render_template('signup.html', form=form)
        
        if User.query.filter_by(email=form.email.data).first():
            flash('Email already registered.', 'danger')
            return render_template('signup.html', form=form)
        
        user = User(
            username=form.username.data,
            email=form.email.data,
            full_name=form.full_name.data,
            role='student',  # Always student
            student_id=form.student_id.data,
            department=form.department.data
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        
        flash('Account created successfully! You can now login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('signup.html', form=form)


@app.route('/register', methods=['GET', 'POST'])
@login_required
def register():
    # Only admin can register new users via this route
    if current_user.role != 'admin':
        flash('Access denied.', 'danger')
        return redirect(url_for('index'))
    
    form = RegisterForm()
    if form.validate_on_submit():
        if User.query.filter_by(username=form.username.data).first():
            flash('Username already exists.', 'danger')
            return render_template('register.html', form=form)
        if User.query.filter_by(email=form.email.data).first():
            flash('Email already registered.', 'danger')
            return render_template('register.html', form=form)
        
        user = User(
            username=form.username.data,
            email=form.email.data,
            full_name=form.full_name.data,
            role=form.role.data,
            student_id=form.student_id.data if form.role.data == 'student' else None,
            department=form.department.data
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash(f'User {user.username} registered successfully!', 'success')
        return redirect(url_for('admin_users'))
    return render_template('register.html', form=form)


# ==================== ADMIN ROUTES ====================

@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    if current_user.role != 'admin':
        flash('Access denied.', 'danger')
        return redirect(url_for('index'))
    
    stats = {
        'total_users': User.query.count(),
        'total_students': User.query.filter_by(role='student').count(),
        'total_lecturers': User.query.filter_by(role='lecturer').count(),
        'total_courses': Course.query.count(),
        'total_exams': Exam.query.count(),
        'total_results': Result.query.count()
    }
    recent_results = Result.query.order_by(Result.submitted_at.desc()).limit(10).all()
    return render_template('admin/dashboard.html', stats=stats, recent_results=recent_results)


@app.route('/admin/users')
@login_required
def admin_users():
    if current_user.role != 'admin':
        flash('Access denied.', 'danger')
        return redirect(url_for('index'))
    
    search = request.args.get('search', '').strip()
    
    if search:
        users = User.query.filter(
            db.or_(
                User.full_name.ilike(f'%{search}%'),
                User.username.ilike(f'%{search}%'),
                User.email.ilike(f'%{search}%'),
                User.student_id.ilike(f'%{search}%')
            )
        ).order_by(User.created_at.desc()).all()
    else:
        users = User.query.order_by(User.created_at.desc()).all()
    
    return render_template('admin/users.html', users=users)


@app.route('/admin/users/add', methods=['GET', 'POST'])
@login_required
def admin_add_user():
    if current_user.role != 'admin':
        flash('Access denied.', 'danger')
        return redirect(url_for('index'))
    
    form = UserForm()
    if form.validate_on_submit():
        if User.query.filter_by(username=form.username.data).first():
            flash('Username already exists.', 'danger')
            return render_template('admin/user_form.html', form=form, title='Add User')
        
        user = User(
            username=form.username.data,
            email=form.email.data,
            full_name=form.full_name.data,
            role=form.role.data,
            student_id=form.student_id.data if form.role.data == 'student' else None,
            department=form.department.data,
            is_active=form.is_active.data
        )
        if form.password.data:
            user.set_password(form.password.data)
        else:
            user.set_password('password123')  # default
        db.session.add(user)
        db.session.commit()
        flash('User added successfully!', 'success')
        return redirect(url_for('admin_users'))
    return render_template('admin/user_form.html', form=form, title='Add User')

@app.route('/admin/users/<int:user_id>/delete')
@login_required
def admin_delete_user(user_id):
    if current_user.role != 'admin':
        flash('Access denied.', 'danger')
        return redirect(url_for('index'))
    
    user = User.query.get_or_404(user_id)
    
    # Prevent admin from deleting themselves
    if user.id == current_user.id:
        flash('You cannot delete your own account.', 'danger')
        return redirect(url_for('admin_users'))
    
    # Prevent deleting the main admin
    if user.username == 'admin':
        flash('You cannot delete the main administrator account.', 'danger')
        return redirect(url_for('admin_users'))
    
    name = user.full_name

    # First delete all results belonging to this user
    Result.query.filter_by(student_id=user.id).delete()

    # Then delete the user
    db.session.delete(user)
    db.session.commit()
    
    flash(f'User "{name}" and all related results have been deleted successfully.', 'success')
    return redirect(url_for('admin_users'))


@app.route('/admin/courses')
@login_required
def admin_courses():
    if current_user.role != 'admin':
        flash('Access denied.', 'danger')
        return redirect(url_for('index'))
    
    courses = Course.query.order_by(Course.code).all()
    return render_template('admin/courses.html', courses=courses)


@app.route('/admin/courses/add', methods=['GET', 'POST'])
@login_required
def admin_add_course():
    if current_user.role != 'admin':
        flash('Access denied.', 'danger')
        return redirect(url_for('index'))
    
    form = CourseForm()
    if form.validate_on_submit():
        if Course.query.filter_by(code=form.code.data).first():
            flash('Course code already exists.', 'danger')
            return render_template('admin/course_form.html', form=form, title='Add Course')
        
        course = Course(
            code=form.code.data.upper(),
            title=form.title.data,
            description=form.description.data,
            department=form.department.data
        )
        db.session.add(course)
        db.session.commit()
        flash('Course added successfully!', 'success')
        return redirect(url_for('admin_courses'))
    return render_template('admin/course_form.html', form=form, title='Add Course')


@app.route('/admin/results')
@login_required
def admin_results():
    if current_user.role != 'admin':
        flash('Access denied.', 'danger')
        return redirect(url_for('index'))
    
    results = Result.query.order_by(Result.submitted_at.desc()).all()
    return render_template('admin/results.html', results=results)


# ==================== LECTURER ROUTES ====================

@app.route('/lecturer/dashboard')
@login_required
def lecturer_dashboard():
    if current_user.role != 'lecturer':
        flash('Access denied.', 'danger')
        return redirect(url_for('index'))
    
    my_exams = Exam.query.filter_by(creator_id=current_user.id).order_by(Exam.created_at.desc()).all()
    total_students_taken = Result.query.join(Exam).filter(Exam.creator_id == current_user.id).count()
    return render_template('lecturer/dashboard.html', exams=my_exams, total_students_taken=total_students_taken)


@app.route('/lecturer/exams')
@login_required
def lecturer_exams():
    if current_user.role != 'lecturer':
        flash('Access denied.', 'danger')
        return redirect(url_for('index'))
    
    exams = Exam.query.filter_by(creator_id=current_user.id).order_by(Exam.created_at.desc()).all()
    return render_template('lecturer/exams.html', exams=exams)


@app.route('/lecturer/exams/create', methods=['GET', 'POST'])
@login_required
def lecturer_create_exam():
    if current_user.role != 'lecturer':
        flash('Access denied.', 'danger')
        return redirect(url_for('index'))
    
    form = ExamForm()
    form.course_id.choices = [(c.id, f'{c.code} - {c.title}') for c in Course.query.order_by(Course.code).all()]
    
    if form.validate_on_submit():
        exam = Exam(
            title=form.title.data,
            description=form.description.data,
            course_id=form.course_id.data,
            creator_id=current_user.id,
            duration_minutes=form.duration_minutes.data,
            pass_mark=form.pass_mark.data,
            is_published=form.is_published.data,
            start_time=form.start_time.data,
            end_time=form.end_time.data
        )
        db.session.add(exam)
        db.session.commit()
        flash('Exam created successfully! Now add questions.', 'success')
        return redirect(url_for('lecturer_manage_questions', exam_id=exam.id))
    return render_template('lecturer/exam_form.html', form=form, title='Create Exam')


@app.route('/lecturer/exams/<int:exam_id>/questions', methods=['GET', 'POST'])
@login_required
def lecturer_manage_questions(exam_id):
    if current_user.role != 'lecturer':
        flash('Access denied.', 'danger')
        return redirect(url_for('index'))
    
    exam = Exam.query.get_or_404(exam_id)
    if exam.creator_id != current_user.id:
        flash('You can only manage your own exams.', 'danger')
        return redirect(url_for('lecturer_exams'))
    
    form = QuestionForm()
    if form.validate_on_submit():
        question = Question(
            exam_id=exam.id,
            question_text=form.question_text.data,
            option_a=form.option_a.data,
            option_b=form.option_b.data,
            option_c=form.option_c.data,
            option_d=form.option_d.data,
            correct_option=form.correct_option.data,
            marks=form.marks.data,
            order=len(exam.questions) + 1
        )
        db.session.add(question)
        
        # Update total marks
        exam.total_marks = sum(q.marks for q in exam.questions) + form.marks.data
        db.session.commit()
        flash('Question added successfully!', 'success')
        return redirect(url_for('lecturer_manage_questions', exam_id=exam.id))
    
    return render_template('lecturer/questions.html', exam=exam, form=form)


@app.route('/lecturer/exams/<int:exam_id>/toggle')
@login_required
def lecturer_toggle_exam(exam_id):
    if current_user.role != 'lecturer':
        flash('Access denied.', 'danger')
        return redirect(url_for('index'))
    
    exam = Exam.query.get_or_404(exam_id)
    if exam.creator_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('lecturer_exams'))
    
    exam.is_published = not exam.is_published
    db.session.commit()
    status = 'published' if exam.is_published else 'unpublished'
    flash(f'Exam has been {status}.', 'success')
    return redirect(url_for('lecturer_exams'))


@app.route('/lecturer/exams/<int:exam_id>/results')
@login_required
def lecturer_exam_results(exam_id):
    if current_user.role != 'lecturer':
        flash('Access denied.', 'danger')
        return redirect(url_for('index'))
    
    exam = Exam.query.get_or_404(exam_id)
    if exam.creator_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('lecturer_exams'))
    
    results = Result.query.filter_by(exam_id=exam.id).order_by(Result.percentage.desc()).all()
    return render_template('lecturer/results.html', exam=exam, results=results)


@app.route('/lecturer/questions/<int:question_id>/delete')
@login_required
def lecturer_delete_question(question_id):
    if current_user.role != 'lecturer':
        flash('Access denied.', 'danger')
        return redirect(url_for('index'))
    
    question = Question.query.get_or_404(question_id)
    exam = question.exam
    if exam.creator_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('lecturer_exams'))
    
    db.session.delete(question)
    exam.total_marks = sum(q.marks for q in exam.questions if q.id != question_id)
    db.session.commit()
    flash('Question deleted.', 'success')
    return redirect(url_for('lecturer_manage_questions', exam_id=exam.id))


# ==================== STUDENT ROUTES ====================

@app.route('/student/dashboard')
@login_required
def student_dashboard():
    if current_user.role != 'student':
        flash('Access denied.', 'danger')
        return redirect(url_for('index'))
    
    # Available published exams
    available_exams = Exam.query.filter_by(is_published=True).all()
    
    # Filter exams student hasn't taken yet
    taken_exam_ids = [r.exam_id for r in Result.query.filter_by(student_id=current_user.id).all()]
    pending_exams = [e for e in available_exams if e.id not in taken_exam_ids]
    
    my_results = Result.query.filter_by(student_id=current_user.id).order_by(Result.submitted_at.desc()).all()
    
    return render_template('student/dashboard.html', 
                           pending_exams=pending_exams, 
                           my_results=my_results)


@app.route('/student/exams')
@login_required
def student_exams():
    if current_user.role != 'student':
        flash('Access denied.', 'danger')
        return redirect(url_for('index'))
    
    available_exams = Exam.query.filter_by(is_published=True).all()
    taken_exam_ids = [r.exam_id for r in Result.query.filter_by(student_id=current_user.id).all()]
    
    return render_template('student/exams.html', 
                           exams=available_exams, 
                           taken_exam_ids=taken_exam_ids)


@app.route('/student/exam/<int:exam_id>/start')
@login_required
def student_start_exam(exam_id):
    if current_user.role != 'student':
        flash('Access denied.', 'danger')
        return redirect(url_for('index'))
    
    exam = Exam.query.get_or_404(exam_id)
    
    if not exam.is_published:
        flash('This exam is not available.', 'warning')
        return redirect(url_for('student_exams'))
    
    # Check if already taken
    existing = Result.query.filter_by(exam_id=exam.id, student_id=current_user.id).first()
    if existing:
        flash('You have already taken this exam.', 'warning')
        return redirect(url_for('student_view_result', result_id=existing.id))
    
    # Check time window if set
    now = datetime.utcnow()
    if exam.start_time and now < exam.start_time:
        flash('This exam has not started yet.', 'warning')
        return redirect(url_for('student_exams'))
    if exam.end_time and now > exam.end_time:
        flash('This exam has already ended.', 'warning')
        return redirect(url_for('student_exams'))
    
    questions = Question.query.filter_by(exam_id=exam.id).order_by(Question.order).all()
    if not questions:
        flash('This exam has no questions yet.', 'warning')
        return redirect(url_for('student_exams'))
    
    return render_template('student/take_exam.html', exam=exam, questions=questions)


@app.route('/student/exam/<int:exam_id>/submit', methods=['POST'])
@login_required
def student_submit_exam(exam_id):
    if current_user.role != 'student':
        return jsonify({'error': 'Access denied'}), 403
    
    exam = Exam.query.get_or_404(exam_id)
    
    # Prevent double submission
    existing = Result.query.filter_by(exam_id=exam.id, student_id=current_user.id).first()
    if existing:
        return jsonify({'error': 'Already submitted'}), 400
    
    answers = request.get_json()
    if not answers:
        return jsonify({'error': 'No answers provided'}), 400
    
    questions = Question.query.filter_by(exam_id=exam.id).all()
    score = 0
    total = 0
    answer_details = {}
    
    for q in questions:
        total += q.marks
        selected = answers.get(str(q.id), '').upper()
        answer_details[str(q.id)] = selected
        if selected == q.correct_option:
            score += q.marks
    
    percentage = (score / total * 100) if total > 0 else 0
    
    result = Result(
        exam_id=exam.id,
        student_id=current_user.id,
        score=score,
        total_marks=total,
        percentage=round(percentage, 2),
        answers=json.dumps(answer_details),
        submitted_at=datetime.utcnow()
    )
    result.grade = result.calculate_grade()
    
    db.session.add(result)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'score': score,
        'total': total,
        'percentage': result.percentage,
        'grade': result.grade,
        'result_id': result.id
    })


@app.route('/student/results')
@login_required
def student_results():
    if current_user.role != 'student':
        flash('Access denied.', 'danger')
        return redirect(url_for('index'))
    
    results = Result.query.filter_by(student_id=current_user.id).order_by(Result.submitted_at.desc()).all()
    return render_template('student/results.html', results=results)


@app.route('/student/result/<int:result_id>')
@login_required
def student_view_result(result_id):
    if current_user.role != 'student':
        flash('Access denied.', 'danger')
        return redirect(url_for('index'))
    
    result = Result.query.get_or_404(result_id)
    if result.student_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('student_results'))
    
    exam = result.exam
    questions = Question.query.filter_by(exam_id=exam.id).order_by(Question.order).all()
    answers = json.loads(result.answers) if result.answers else {}
    
    return render_template('student/view_result.html', 
                           result=result, 
                           exam=exam, 
                           questions=questions, 
                           answers=answers)


# ==================== INIT ====================

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        create_default_data()
    app.run(debug=True, host='0.0.0.0', port=5000)
