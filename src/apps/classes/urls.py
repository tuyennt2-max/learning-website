from django.urls import path

from apps.attendance.views import roll_call
from apps.students import views as students
from . import views

urlpatterns = [
    path("students/", students.directory, name="student_directory"),
    path("<int:pk>/students/<int:student_id>/", students.profile, name="student_profile"),
    path("<int:pk>/students/<int:student_id>/remove/", students.remove, name="student_remove"),
    path("<int:pk>/attendance/", roll_call, name="roll_call"),
    path("<int:pk>/attendance/<int:lesson_id>/", roll_call, name="lesson_book"),
    path("<int:pk>/students/", views.members, name="class_members"),
    path("<int:pk>/students/new/", views.members, {"new": True}, name="class_new_student"),
    path("new/", views.classroom_form, name="class_create"),
    path("<int:pk>/edit/", views.classroom_form, name="class_edit"),
    path("<int:pk>/archive/", views.change_archive, {"archive": True}, name="class_archive"),
    path("<int:pk>/restore/", views.change_archive, {"archive": False}, name="class_restore"),
]
