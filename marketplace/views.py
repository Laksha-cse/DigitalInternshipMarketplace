from django.shortcuts import render
from marketplace.mongodb import db
from bson import ObjectId


def home(request):
    return render(request, "home.html")


def register(request):

    if request.method == "POST":

        name = request.POST.get("name")
        email = request.POST.get("email")
        password = request.POST.get("password")
        role = request.POST.get("role")

        user_data = {
            "name": name,
            "email": email,
            "password": password,
            "role": role
        }

        if role == "student":
            db.students.insert_one(user_data)

        elif role == "company":
            db.companies.insert_one(user_data)

        return render(
            request,
            "register.html",
            {
                "success": "Account created successfully!"
            }
        )

    return render(request, "register.html")


def login_view(request):

    if request.method == "POST":

        email = request.POST.get("email")
        password = request.POST.get("password")

        # STUDENT LOGIN

        user = db.students.find_one({
            "email": email,
            "password": password
        })

        if user:

            request.session["student_email"] = user["email"]

            return render(
                request,
                "student_dashboard.html",
                {
                    "name": user["name"]
                }
            )

        # COMPANY LOGIN

        user = db.companies.find_one({
            "email": email,
            "password": password
        })

        if user:

            request.session["company_email"] = user["email"]

            return render(
                request,
                "company_dashboard.html",
                {
                    "company": user
                }
            )

        return render(
            request,
            "login.html",
            {
                "error": "Invalid email or password."
            }
        )

    return render(request, "login.html")


def student_profile(request):

    if request.method == "POST":

        name = request.POST.get("name")
        email = request.POST.get("email")
        college = request.POST.get("college")
        course = request.POST.get("course")
        year = request.POST.get("year")
        skills = request.POST.get("skills")
        about = request.POST.get("about")

        profile_data = {
            "name": name,
            "email": email,
            "college": college,
            "course": course,
            "year": year,
            "skills": skills,
            "about": about
        }

        db.students.update_one(
            {"email": email},
            {"$set": profile_data},
            upsert=True
        )

        return render(
            request,
            "student_profile.html",
            {
                "success": "Profile saved successfully!"
            }
        )

    return render(request, "student_profile.html")


def internships(request):

    # Search and filter values

    search = request.GET.get(
        "search",
        ""
    ).strip().lower()

    location = request.GET.get(
        "location",
        ""
    ).strip().lower()

    skill = request.GET.get(
        "skill",
        ""
    ).strip().lower()

    # Get all internships

    internship_list = list(
        db.internships.find({})
    )

    # SEARCH BY TITLE OR COMPANY

    if search:

        internship_list = [
            internship
            for internship in internship_list
            if search in internship.get(
                "title",
                ""
            ).lower()
            or search in internship.get(
                "company",
                ""
            ).lower()
        ]

    # FILTER BY LOCATION

    if location:

        internship_list = [
            internship
            for internship in internship_list
            if location in internship.get(
                "location",
                ""
            ).lower()
        ]

    # FILTER BY SKILL

    if skill:

        internship_list = [
            internship
            for internship in internship_list
            if any(
                skill in required_skill.lower()
                for required_skill
                in internship.get(
                    "skills",
                    []
                )
            )
        ]

    # Get logged-in student

    student = None

    if request.session.get(
        "student_email"
    ):

        student = db.students.find_one({
            "email":
                request.session.get(
                    "student_email"
                )
        })

    # Student skills

    student_skills = []

    if student and student.get(
        "skills"
    ):

        student_skills = [
            current_skill.strip().lower()
            for current_skill
            in student["skills"].split(",")
            if current_skill.strip()
        ]

    # Calculate matching percentage

    for internship in internship_list:

        # Convert MongoDB ObjectId
        # into a normal string field

        internship["id"] = str(
            internship["_id"]
        )

        required_skills = [
            current_skill.strip().lower()
            for current_skill
            in internship.get(
                "skills",
                []
            )
            if current_skill.strip()
        ]

        matching_skills = (
            set(student_skills)
            & set(required_skills)
        )

        if required_skills:

            match_percentage = int(
                (
                    len(matching_skills)
                    / len(required_skills)
                ) * 100
            )

        else:

            match_percentage = 0

        internship[
            "match_percentage"
        ] = match_percentage

    return render(
        request,
        "internships.html",
        {
            "internships":
                internship_list
        }
    )


def apply_internship(
    request,
    internship_id
):

    student_email = request.session.get(
        "student_email"
    )

    if not student_email:

        return render(
            request,
            "login.html",
            {
                "error":
                    "Please login as a student before applying."
            }
        )

    try:

        internship = db.internships.find_one({
            "_id":
                ObjectId(internship_id)
        })

    except Exception:

        internship = None

    if not internship:

        return render(
            request,
            "internships.html",
            {
                "error":
                    "Internship not found."
            }
        )

    # Check if already applied

    existing_application = (
        db.applications.find_one(
            {
                "student_email":
                    student_email,

                "internship_id":
                    internship_id
            }
        )
    )

    if existing_application:

        return render(
            request,
            "application_success.html",
            {
                "internship":
                    internship,

                "already_applied":
                    True
            }
        )

    # Get student

    student = db.students.find_one({
        "email":
            student_email
    })

    # Create application

    application = {

        "student_email":
            student_email,

        "student_name":
            student.get(
                "name",
                ""
            ),

        "internship_id":
            internship_id,

        "internship_title":
            internship.get(
                "title",
                ""
            ),

        "company":
            internship.get(
                "company",
                ""
            ),

        "company_email":
            internship.get(
                "company_email",
                ""
            ),

        "status":
            "Pending"
    }

    db.applications.insert_one(
        application
    )

    return render(
        request,
        "application_success.html",
        {
            "internship":
                internship
        }
    )


def my_applications(request):

    student_email = request.session.get(
        "student_email"
    )

    if not student_email:

        return render(
            request,
            "login.html",
            {
                "error":
                    "Please login as a student first."
            }
        )

    applications = list(
        db.applications.find(
            {
                "student_email":
                    student_email
            },
            {
                "_id": 0
            }
        )
    )

    return render(
        request,
        "my_applications.html",
        {
            "applications":
                applications
        }
    )


def company_dashboard(request):

    company_email = request.session.get(
        "company_email"
    )

    if not company_email:

        return render(
            request,
            "login.html",
            {
                "error":
                    "Please login as a company first."
            }
        )

    company = db.companies.find_one({
        "email":
            company_email
    })

    return render(
        request,
        "company_dashboard.html",
        {
            "company":
                company
        }
    )


def post_internship(request):

    company_email = request.session.get(
        "company_email"
    )

    if not company_email:

        return render(
            request,
            "login.html",
            {
                "error":
                    "Please login as a company first."
            }
        )

    company = db.companies.find_one({
        "email":
            company_email
    })

    if request.method == "POST":

        title = request.POST.get(
            "title"
        )

        description = request.POST.get(
            "description"
        )

        location = request.POST.get(
            "location"
        )

        duration = request.POST.get(
            "duration"
        )

        stipend = request.POST.get(
            "stipend"
        )

        skills = request.POST.get(
            "skills"
        )

        skill_list = [
            current_skill.strip()
            for current_skill
            in skills.split(",")
            if current_skill.strip()
        ]

        internship_data = {

            "title":
                title,

            "company":
                company.get(
                    "name",
                    ""
                ),

            "company_email":
                company_email,

            "description":
                description,

            "location":
                location,

            "duration":
                duration,

            "stipend":
                stipend,

            "skills":
                skill_list
        }

        db.internships.insert_one(
            internship_data
        )

        return render(
            request,
            "post_internship.html",
            {
                "success":
                    "Internship posted successfully!"
            }
        )

    return render(
        request,
        "post_internship.html"
    )


def company_applicants(request):

    company_email = request.session.get(
        "company_email"
    )

    if not company_email:

        return render(
            request,
            "login.html",
            {
                "error":
                    "Please login as a company first."
            }
        )

    applications = list(
        db.applications.find(
            {
                "company_email":
                    company_email
            },
            {
                "_id": 0
            }
        )
    )

    return render(
        request,
        "company_applicants.html",
        {
            "applications":
                applications
        }
    )


def update_application_status(
    request,
    student_email,
    internship_title,
    status
):

    company_email = request.session.get(
        "company_email"
    )

    if not company_email:

        return render(
            request,
            "login.html",
            {
                "error":
                    "Please login as a company first."
            }
        )

    db.applications.update_one(
        {
            "student_email":
                student_email,

            "internship_title":
                internship_title,

            "company_email":
                company_email
        },
        {
            "$set": {
                "status":
                    status
            }
        }
    )

    return company_applicants(request)


def logout_view(request):

    request.session.flush()

    return render(
        request,
        "home.html"
    )