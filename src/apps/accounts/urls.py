from django.contrib.auth import views as auth
from django.urls import path

from . import views
from .forms import LoginForm


def form_page(view, title, **kwargs):
    return view.as_view(template_name="auth/form.html", extra_context={"title": title}, **kwargs)


urlpatterns = [
    path("register/", views.register, name="register"),
    path("login/", form_page(auth.LoginView, "Đăng nhập", authentication_form=LoginForm,
                             redirect_authenticated_user=True), name="login"),
    path("logout/", auth.LogoutView.as_view(), name="logout"),
    path("account/", views.account, name="account"),
    path("teacher/", views.teacher, name="teacher"),
    path("teacher/password/", views.teacher_password_change, name="teacher_password_change"),
    path("student/password/", views.student_password_change, name="student_password_change"),
    path("student/", views.student, name="student"),
    path("password/reset/", form_page(auth.PasswordResetView, "Quên mật khẩu",
         email_template_name="auth/reset_email.txt", subject_template_name="auth/subject.txt"),
         name="password_reset"),
    path("password/sent/", form_page(auth.PasswordResetDoneView, "Kiểm tra email"),
         name="password_reset_done"),
    path("password/reset/<uidb64>/<token>/", form_page(auth.PasswordResetConfirmView,
         "Đặt mật khẩu mới"), name="password_reset_confirm"),
    path("password/complete/", form_page(auth.PasswordResetCompleteView,
         "Đã đổi mật khẩu"), name="password_reset_complete"),
]
