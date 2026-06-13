from flask import Flask, render_template, request, session, redirect, send_from_directory
import os
import PyPDF2
import requests
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "placementportal"
UPLOAD_FOLDER = "uploads"

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
# Database Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///placement.db'

# Initialize Database
db = SQLAlchemy(app)

# =========================
# Student Table
# =========================
class Student(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100))

    email = db.Column(db.String(100))

    password = db.Column(db.String(100))

    phone = db.Column(db.String(20))

    roll_number = db.Column(db.String(50))

    branch = db.Column(db.String(50))

    cgpa = db.Column(db.String(10))

    skills = db.Column(db.String(200))

    resume = db.Column(db.String(200))

    profile_pic = db.Column(
    db.String(200)
)

# Job Table
# =========================
class Job(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    company = db.Column(db.String(100))

    role = db.Column(db.String(100))

    package = db.Column(db.String(50))

# Application Table
# =========================
class Application(db.Model):

    id = db.Column(db.Integer,
                   primary_key=True)

    student_name = db.Column(
        db.String(100)
    )

    company = db.Column(
        db.String(100)
    )

    role = db.Column(
        db.String(100)
    )

    qualification = db.Column(
        db.String(200)
    )

    experience = db.Column(
        db.String(200)
    )

    about = db.Column(
        db.String(500)
    )

    status = db.Column(
        db.String(50),
        default="Pending"
    )
class Interview(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    student_name = db.Column(db.String(100))

    company = db.Column(db.String(100))

    role = db.Column(db.String(100))

    interview_date = db.Column(db.String(100))

    interview_time = db.Column(db.String(100))

    interview_mode = db.Column(db.String(100))

class Company(db.Model):

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    company_name = db.Column(
        db.String(100)
    )

    email = db.Column(
        db.String(100)
    )

    password = db.Column(
        db.String(100)
    )


# =========================
# Home Page
# =========================
@app.route("/")
def home():
    return render_template("index.html")


# =========================
# Registration Page
# =========================
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"]

        email = request.form["email"]

        password = request.form["password"]

        hashed_password = generate_password_hash(password)

        phone = request.form["phone"]

        roll_number = request.form["roll_number"]

        branch = request.form["branch"]

        cgpa = request.form["cgpa"]

        skills = request.form["skills"]

        new_student = Student(

            name=name,

            email=email,

            password=hashed_password,

            phone=phone,

            roll_number=roll_number,

            branch=branch,

            cgpa=cgpa,

            skills=skills
        )

        db.session.add(new_student)

        db.session.commit()

        session["student_name"] = new_student.name

        jobs = Job.query.all()

        return render_template(
            "dashboard.html",
            name=new_student.name,
            jobs=jobs
        )

    return render_template("register.html")


# Login Page
# =========================
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]

        password = request.form["password"]

        # Find student by email
        student = Student.query.filter_by(email=email).first()

        # Check if student exists
        if student:

            # Check password
            if check_password_hash(student.password, password):
                session["student_name"] = student.name
                # Get all jobs

                return redirect("/dashboard")
                  
                

            else:
                return "Wrong Password"

        else:
            return "User Not Found"

    return render_template("login.html")

@app.route("/dashboard")
def dashboard():

    if "student_name" not in session:
        return redirect("/login")

    # Get search text
    search = request.args.get("search")

    # If searching
    if search:

        jobs = Job.query.filter(
            Job.company.contains(search) |
            Job.role.contains(search)
        ).all()

    else:
        jobs = Job.query.all()

    return render_template(
        "dashboard.html",
        name=session["student_name"],
        jobs=jobs
    )

@app.route(
    "/job_application/<int:job_id>",
    methods=["GET", "POST"]
)
def job_application(job_id):

    if "student_name" not in session:
        return redirect("/login")

    job = Job.query.get(job_id)

    if request.method == "POST":

        qualification = request.form[
            "qualification"
        ]

        experience = request.form[
            "experience"
        ]

        about = request.form[
            "about"
        ]

        new_application = Application(

            student_name=session["student_name"],

            company=job.company,

            role=job.role,

            qualification=qualification,

            experience=experience,

            about=about
        )

        db.session.add(new_application)

        db.session.commit()

        return redirect("/applications")

    return render_template(
        "job_application.html",
        job=job
    )
# =========================
# Apply for Job
@app.route("/apply/<int:job_id>/<student_name>")
def apply(job_id, student_name):

    job = Job.query.get(job_id)

    new_application = Application(

        student_name=student_name,

        company=job.company,

        role=job.role
    )

    db.session.add(new_application)

    db.session.commit()

    return redirect("/applications")


# My Applications Page
@app.route("/applications")
def applications():

    if "student_name" not in session:
        return redirect("/login")

    student_name = session["student_name"]

    student_applications = Application.query.filter_by(
        student_name=student_name
    ).all()

    return render_template(
        "applications.html",
        applications=student_applications
    )

# Admin Panel
@app.route("/admin", methods=["GET", "POST"])
def admin():

    if request.method == "POST":

        company = request.form["company"]

        role = request.form["role"]

        package = request.form["package"]

        # Create new job
        new_job = Job(
            company=company,
            role=role,
            package=package
        )

        # Save job
        db.session.add(new_job)

        db.session.commit()

        return render_template("job_success.html")

    return render_template("admin.html")

@app.route("/upload_resume", methods=["GET", "POST"])
def upload_resume():

    if "student_name" not in session:
        return redirect("/login")

    if request.method == "POST":

        file = request.files["resume"]

        filename = file.filename

        # Save file
        file.save(
            os.path.join(
                app.config["UPLOAD_FOLDER"],
                filename
            )
        )

        # Find current student
        student = Student.query.filter_by(
            name=session["student_name"]
        ).first()

        # Save resume filename in database
        student.resume = filename

        db.session.commit()

        return render_template(
         "resume_success.html"
)

    return render_template("upload_resume.html")

@app.route(
    "/upload_profile_pic",
    methods=["GET", "POST"]
)
def upload_profile_pic():

    if "student_name" not in session:
        return redirect("/login")

    if request.method == "POST":

        file = request.files["profile_pic"]

        filename = file.filename

        file.save(
            os.path.join(
                app.config["UPLOAD_FOLDER"],
                filename
            )
        )

        student = Student.query.filter_by(
            name=session["student_name"]
        ).first()

        student.profile_pic = filename

        db.session.commit()

        return redirect("/profile")

    return render_template(
        "upload_profile_pic.html"
    )

@app.route("/resume/<filename>")
def resume(filename):

    return send_from_directory(
        app.config["UPLOAD_FOLDER"],
        filename
    )

@app.route("/logout")
def logout():

    session.pop("student_name", None)

    return redirect("/login")

@app.route("/profile")
def profile():

    if "student_name" not in session:
        return redirect("/login")

    student = Student.query.filter_by(
        name=session["student_name"]
    ).first()

    return render_template(
        "profile.html",
        student=student
    )
@app.route("/company_register", methods=["GET", "POST"])
def company_register():

    if request.method == "POST":

        company_name = request.form["company_name"]

        email = request.form["email"]

        password = request.form["password"]

        new_company = Company(
            company_name=company_name,
            email=email,
            password=password
        )

        db.session.add(new_company)

        db.session.commit()

        return render_template("company_success.html")

    return render_template(
        "company_register.html"
    )

@app.route("/company_login", methods=["GET", "POST"])
def company_login():

    if request.method == "POST":

        email = request.form["email"]

        password = request.form["password"]

        company = Company.query.filter_by(
            email=email
        ).first()

        if company:

            if company.password == password:

                session["company_name"] = company.company_name

                return redirect("/company_dashboard")

            else:
                return "Wrong Password"

        else:
            return "Company Not Found"

    return render_template(
        "company_login.html"
    )
@app.route("/company_dashboard")
def company_dashboard():

    if "company_name" not in session:
        return redirect("/company_login")

    jobs = Job.query.filter_by(
        company=session["company_name"]
    ).all()

    return render_template(
        "company_dashboard.html",
        jobs=jobs,
        company_name=session["company_name"]
    )
# ADD JOB
@app.route("/add_job", methods=["GET", "POST"])
def add_job():

    if request.method == "POST":

        company = request.form["company"]

        role = request.form["role"]

        package = request.form["package"]

        new_job = Job(
            company=company,
            role=role,
            package=package
        )

        db.session.add(new_job)

        db.session.commit()

        return redirect("/company_dashboard")

    return render_template("add_job.html")


# MANAGE APPLICATIONS
@app.route("/manage_applications")
def manage_applications():

    if "company_name" not in session:
        return redirect("/company_login")

    applications = Application.query.filter_by(
        company=session["company_name"]
    ).all()

    return render_template(
        "admin_applications.html",
        applications=applications
    )
# ACCEPT APPLICATION
@app.route("/accept/<int:id>")
def accept_application(id):

    application = Application.query.get(id)

    application.status = "Accepted"

    db.session.commit()

    return redirect("/manage_applications")


# REJECT APPLICATION
@app.route("/reject/<int:id>")
def reject_application(id):

    application = Application.query.get(id)

    application.status = "Rejected"

    db.session.commit()

    return redirect("/manage_applications")
@app.route("/analytics")
def analytics():

    total_students = Student.query.count()

    total_jobs = Job.query.count()

    total_applications = Application.query.count()

    return render_template(
        "analytics.html",
        total_students=total_students,
        total_jobs=total_jobs,
        total_applications=total_applications
    )

@app.route("/charts")
def charts():

    total_students = Student.query.count()

    total_jobs = Job.query.count()

    total_applications = Application.query.count()

    labels = [
        "Students",
        "Jobs",
        "Applications"
    ]

    values = [
        total_students,
        total_jobs,
        total_applications
    ]

    return render_template(
        "charts.html",
        labels=labels,
        values=values
    )

@app.route("/admin_applications")
def admin_applications():

    applications = Application.query.all()

    return render_template(
        "admin_applications.html",
        applications=applications
    )

@app.route("/shortlist/<int:id>")
def shortlist(id):

    application = Application.query.get(id)

    application.status = "Shortlisted"

    db.session.commit()

    return redirect("/admin_applications")

@app.route("/reject/<int:id>")
def reject(id):

    application = Application.query.get(id)

    application.status = "Rejected"

    db.session.commit()

    return redirect("/admin_applications")

@app.route(
    "/schedule_interview/<int:id>",
    methods=["GET", "POST"]
)
def schedule_interview_admin(id):

    app_data = Application.query.get(id)

    if request.method == "POST":

        interview = Interview(

            student_name=
            app_data.student_name,

            company=
            app_data.company,

            role=
            app_data.role,

            interview_date=
            request.form["date"],

            interview_time=
            request.form["time"],

            interview_mode=
            request.form["mode"]
        )

        db.session.add(interview)

        app_data.status = (
            "Interview Scheduled"
        )

        db.session.commit()

        return redirect(
            "/manage_applications"
        )

    return render_template(
        "schedule.html",
        app=app_data
    ) 
@app.route("/my_interviews")
def my_interviews():

    if "student_name" not in session:
        return redirect("/login")

    interviews = Interview.query.filter_by(
        student_name=session["student_name"]
    ).all()

    return render_template(
        "my_interviews.html",
        interviews=interviews
    )

@app.route("/live_jobs")
def live_jobs():

    url = "https://jsearch.p.rapidapi.com/search"

    querystring = {
        "query": "software developer jobs in India",
        "page": "1",
        "num_pages": "1"
    }

    headers = {
        "X-RapidAPI-Key": "e8987eab35msh27a520a644f5cecp18ebfajsn91c5f3e3782e",
        "X-RapidAPI-Host": "jsearch.p.rapidapi.com"
    }

    response = requests.get(
        url,
        headers=headers,
        params=querystring
    )

    data = response.json()

    jobs = data.get("data", [])

    return render_template(
        "live_jobs.html",
        jobs=jobs
    )
    

@app.route("/ai_screening", methods=["GET", "POST"])
def ai_screening():

    score = 0

    matched_skills = []

    missing_skills = []

    if request.method == "POST":

        file = request.files["resume"]

        filepath = os.path.join(
            app.config["UPLOAD_FOLDER"],
            file.filename
        )

        file.save(filepath)

        # Read PDF
        text = ""

        with open(filepath, "rb") as pdf_file:

            reader = PyPDF2.PdfReader(pdf_file)

            for page in reader.pages:

                text += page.extract_text()

        text = text.lower()

        # Skills to check
        skills = [
            "python",
            "java",
            "sql",
            "html",
            "css",
            "javascript",
            "machine learning",
            "flask"
        ]

        # Match skills
        for skill in skills:

            if skill in text:

                matched_skills.append(skill)

                score += 10

            else:

                missing_skills.append(skill)

    return render_template(
        "ai_screening.html",
        score=score,
        matched_skills=matched_skills,
        missing_skills=missing_skills
    )

@app.route("/schedule_interview/<int:id>", methods=["GET", "POST"])
def schedule_interview(id):

    app_data = Application.query.get(id)

    if request.method == "POST":

        interview = Interview(
            student_name=app_data.student_name,
            company=app_data.company,
            role=app_data.role,
            interview_date=request.form["date"],
            interview_time=request.form["time"],
            interview_mode=request.form["mode"]
        )

        db.session.add(interview)

        app_data.status = "Interview Scheduled"

        db.session.commit()

        return redirect("/manage_applications")

    return render_template(
        "schedule.html",
        app=app_data
    )
# Run Application
if __name__ == "__main__":

    with app.app_context():

        db.create_all()

        if not Job.query.first():

            job1 = Job(
                company="Infosys",
                role="Software Developer",
                package="6 LPA"
            )

            job2 = Job(
                company="TCS",
                role="Web Developer",
                package="5 LPA"
            )

            db.session.add(job1)
            db.session.add(job2)

            db.session.commit()

    app.run(debug=True)