from django.urls import path
from django.contrib.auth import views as auth_views
from django.urls import reverse_lazy
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("courses/", views.register_courses, name="courses"),
    path("results/", views.results, name="results"),
    path("profile/", views.profile, name="profile"),
    path("set-password/", views.activate_view, name="set_password"),
    path("change-password/", auth_views.PasswordChangeView.as_view(
        template_name="students/change_password.html", success_url=reverse_lazy("password_changed")),
        name="change_password"),
    path("password-changed/", auth_views.PasswordChangeDoneView.as_view(
        template_name="students/password_changed.html"), name="password_changed"),
]
