# Online Examination and Result Management System
## Tamale Technical University (TaTU)

A complete web-based Online Examination and Result Management System built with Python Flask for Tamale Technical University.

### Features

- **Multi-role Authentication**: Admin, Lecturer, and Student roles
- **Course Management**: Create and manage academic courses
- **Exam Management**: Create exams with multiple-choice questions
- **Online Examination**: Timed exams with automatic submission
- **Automatic Grading**: Instant scoring of MCQ exams
- **Result Management**: View, filter, and export results
- **Student Dashboard**: View available exams and personal results
- **Responsive Design**: Works on desktop and mobile devices
- **TaTU Branding**: Customized for Tamale Technical University

### Technology Stack

- **Backend**: Python 3 + Flask
- **Database**: SQLite (easy to switch to PostgreSQL/MySQL)
- **Frontend**: HTML5, Bootstrap 5, JavaScript
- **Authentication**: Flask-Login
- **Forms**: Flask-WTF

### Installation & Setup (VS Code / Any IDE)

1. **Clone or extract** this project folder.

2. **Open the folder** in VS Code (or PyCharm, etc.).

3. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv
   ```
   - Windows: `venv\Scripts\activate`
   - macOS/Linux: `source venv/bin/activate`

4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

5. **Run the application**:
   ```bash
   python app.py
   ```

6. Open your browser and go to: **http://127.0.0.1:5000**

### Default Login Credentials

| Role     | Username          | Password   |
|----------|-------------------|------------|
| Admin    | admin             | admin123   |
| Lecturer | lecturer1         | lecturer123|
| Student  | student1          | student123 |

**Important**: Change these passwords after first login in a real deployment.

### Project Structure

```
tatu_exam_system/
├── app.py                 # Main application entry point
├── models.py              # Database models
├── forms.py               # WTForms definitions
├── requirements.txt
├── README.md
├── templates/             # HTML templates
│   ├── base.html
│   ├── login.html
│   ├── register.html
│   ├── admin/
│   ├── lecturer/
│   └── student/
├── static/
│   ├── css/style.css
│   └── js/main.js
└── instance/              # SQLite database will be created here
```

### How to Use

1. **Admin**:
   - Login as admin
   - Create Lecturers and Students
   - Create Courses
   - Oversee the system

2. **Lecturer**:
   - Login as lecturer
   - Create Exams under courses
   - Add Questions (Multiple Choice)
   - View student results for your exams

3. **Student**:
   - Login as student
   - View available exams
   - Take exams (timer enforced)
   - View personal results and scores

### Extending the System

- Add more question types (True/False, Short Answer)
- Implement file upload for questions
- Add PDF report generation
- Integrate email notifications
- Switch database to PostgreSQL for production
- Add proctoring features

### Notes for Academic Project

This system is designed as a solid foundation for final-year projects, course assignments, or departmental use at TaTU. You can expand it with additional features as required by your supervisors.

### License

This project is provided for educational purposes for students and staff of Tamale Technical University.
