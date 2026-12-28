from flask_wtf import FlaskForm  # type: ignore
from wtforms import StringField, PasswordField, SubmitField, SelectField, TextAreaField, IntegerField, BooleanField, DateTimeLocalField  # type: ignore
from wtforms.validators import DataRequired, Email, EqualTo, Length, Optional, NumberRange  # type: ignore


class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')


class RegisterForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=80)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    full_name = StringField('Full Name', validators=[DataRequired(), Length(max=150)])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    role = SelectField('Role', choices=[('student', 'Student'), ('lecturer', 'Lecturer')], validators=[DataRequired()])
    student_id = StringField('Student ID (for students)', validators=[Optional(), Length(max=50)])
    department = StringField('Department', validators=[Optional(), Length(max=100)])
    submit = SubmitField('Register')


class CourseForm(FlaskForm):
    code = StringField('Course Code', validators=[DataRequired(), Length(max=20)])
    title = StringField('Course Title', validators=[DataRequired(), Length(max=200)])
    description = TextAreaField('Description', validators=[Optional()])
    department = StringField('Department', validators=[Optional(), Length(max=100)])
    submit = SubmitField('Save Course')


class ExamForm(FlaskForm):
    title = StringField('Exam Title', validators=[DataRequired(), Length(max=200)])
    description = TextAreaField('Description / Instructions', validators=[Optional()])
    course_id = SelectField('Course', coerce=int, validators=[DataRequired()])
    duration_minutes = IntegerField('Duration (minutes)', validators=[DataRequired(), NumberRange(min=5, max=300)], default=60)
    pass_mark = IntegerField('Pass Mark (%)', validators=[DataRequired(), NumberRange(min=0, max=100)], default=40)
    is_published = BooleanField('Publish Exam')
    start_time = DateTimeLocalField('Start Time (optional)', format='%Y-%m-%dT%H:%M', validators=[Optional()])
    end_time = DateTimeLocalField('End Time (optional)', format='%Y-%m-%dT%H:%M', validators=[Optional()])
    submit = SubmitField('Save Exam')


class QuestionForm(FlaskForm):
    question_text = TextAreaField('Question', validators=[DataRequired()])
    option_a = StringField('Option A', validators=[DataRequired(), Length(max=500)])
    option_b = StringField('Option B', validators=[DataRequired(), Length(max=500)])
    option_c = StringField('Option C', validators=[DataRequired(), Length(max=500)])
    option_d = StringField('Option D', validators=[DataRequired(), Length(max=500)])
    correct_option = SelectField('Correct Answer', choices=[('A', 'A'), ('B', 'B'), ('C', 'C'), ('D', 'D')], validators=[DataRequired()])
    marks = IntegerField('Marks', validators=[DataRequired(), NumberRange(min=1, max=20)], default=1)
    submit = SubmitField('Add Question')


class UserForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=80)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    full_name = StringField('Full Name', validators=[DataRequired(), Length(max=150)])
    password = PasswordField('Password', validators=[Optional(), Length(min=6)])
    role = SelectField('Role', choices=[('admin', 'Admin'), ('lecturer', 'Lecturer'), ('student', 'Student')], validators=[DataRequired()])
    student_id = StringField('Student ID', validators=[Optional(), Length(max=50)])
    department = StringField('Department', validators=[Optional(), Length(max=100)])
    is_active = BooleanField('Active', default=True)
    submit = SubmitField('Save User')
