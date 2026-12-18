from django.contrib import messages
from django.contrib.auth.views import PasswordChangeView
from django.urls import reverse_lazy
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.shortcuts import redirect, render
from django.views.decorators.debug import sensitive_post_parameters
from django.views.decorators.http import require_http_methods

from apps.students.models import Student
from .forms import RegistrationForm, AccountPasswordForm
from .models import User
from .permissions import account_role, require_role
from .selectors import dashboard


@sensitive_post_parameters("password1", "password2")
@require_http_methods(["GET", "POST"])
def register(request):
    if request.user.is_authenticated:
        return redirect("account")
    form = RegistrationForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        try:
            user = form.save()
        except IntegrityError:
            if Student.objects.filter(full_name__iexact=form.cleaned_data["full_name"]).exists():
                form.add_error("full_name", form.fields["full_name"].error_messages["duplicate_name"])
            elif User.objects.filter(username=form.cleaned_data["username"]).exists():
                form.add_error("username", "Tài khoản đã tồn tại.")
            else:
                raise
        else:
            login(request, user)
            return redirect("student")
    return render(request, "auth/form.html", {"form": form, "title": "Đăng ký học sinh"})


@login_required
def account(request):
    return redirect(account_role(request.user))


@require_role("teacher")
def teacher(request):
    return render(request, "dashboard.html", dashboard(request.user, teacher=True, offset=request.GET.get("week", 0)))


@require_role("student")
def student(request):
    return render(request, "dashboard.html", dashboard(
        request.user, teacher=False, offset=request.GET.get("week", 0), month=request.GET.get("month"),
    ))


class AccountPasswordChange(PasswordChangeView):
    template_name = "auth/password.html"
    form_class = AccountPasswordForm
    success_url = reverse_lazy("teacher")
    extra_context = {"title": "Đổi mật khẩu"}

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "Đã đổi mật khẩu thành công.", extra_tags="password")
        return response


teacher_password_change = require_role("teacher")(AccountPasswordChange.as_view())
student_password_change = require_role("student")(AccountPasswordChange.as_view(
    success_url=reverse_lazy("student"), extra_context={"title": "Đổi mật khẩu", "student_page": True},
))
