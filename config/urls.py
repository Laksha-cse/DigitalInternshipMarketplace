from django.contrib import admin
from django.urls import path

from marketplace.views import (
    home,
    register,
    login_view,
    logout_view,
    student_profile,
    internships,
    apply_internship,
    my_applications,
    company_dashboard,
    post_internship,
    company_applicants,
    update_application_status
)


urlpatterns = [

    path(
        "admin/",
        admin.site.urls
    ),

    path(
        "",
        home,
        name="home"
    ),

    path(
        "register/",
        register,
        name="register"
    ),

    path(
        "login/",
        login_view,
        name="login"
    ),

    path(
        "logout/",
        logout_view,
        name="logout"
    ),

    path(
        "profile/",
        student_profile,
        name="student_profile"
    ),

    path(
        "internships/",
        internships,
        name="internships"
    ),

    path(
        "apply/<str:internship_id>/",
        apply_internship,
        name="apply_internship"
    ),

    path(
        "my-applications/",
        my_applications,
        name="my_applications"
    ),

    path(
        "company-dashboard/",
        company_dashboard,
        name="company_dashboard"
    ),

    path(
        "post-internship/",
        post_internship,
        name="post_internship"
    ),

    path(
        "company-applicants/",
        company_applicants,
        name="company_applicants"
    ),

    path(
        "update-application/<str:student_email>/<str:internship_title>/<str:status>/",
        update_application_status,
        name="update_application_status"
    ),

]