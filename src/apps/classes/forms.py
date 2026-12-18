from django import forms
from apps.students.models import Student
from apps.enrollments.models import Enrollment

from .models import Classroom


class ClassroomForm(forms.ModelForm):
    class Meta:
        model = Classroom
        fields = ("name", "mode", "tuition", "description")
        labels = {
            "name": "Tên lớp", "mode": "Hình thức học",
            "tuition": "Học phí (đồng)", "description": "Mô tả",
        }
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
        }


class StudentChoice(forms.ModelChoiceField):
    def label_from_instance(self, student):
        return f"{student.full_name} · {student.user.username}"


class EnrollForm(forms.Form):
    student = StudentChoice(label="Học sinh đã đăng ký", queryset=Student.objects.none())

    def __init__(self, *args, room, **kwargs):
        super().__init__(*args, **kwargs)
        enrolled = Enrollment.objects.filter(classroom=room, status="active").values("student_id")
        self.fields["student"].queryset = Student.objects.filter(
            user__is_active=True, user__is_staff=False, user__is_superuser=False,
        ).exclude(pk__in=enrolled).select_related("user").order_by("full_name")


DAYS = ["Thứ 2", "Thứ 3", "Thứ 4", "Thứ 5", "Thứ 6", "Thứ 7", "Chủ nhật"]


class SlotForm(forms.Form):
    day = forms.ChoiceField(label="Ngày học", choices=[
        ("", "Chọn thứ"), *enumerate(DAYS), ("date", "Ngày cụ thể"),
    ])
    date = forms.DateField(label="Ngày cụ thể", required=False,
                           widget=forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}))
    time = forms.TimeField(label="Giờ bắt đầu", input_formats=["%H:%M"],
                           widget=forms.TimeInput(format="%H:%M", attrs={"type": "time"}))

    end = forms.TimeField(label="Giờ kết thúc", input_formats=["%H:%M"],
                          widget=forms.TimeInput(format="%H:%M", attrs={"type": "time"}),
                          error_messages={"required": "Chọn giờ kết thúc."})

    def clean(self):
        data = super().clean()
        if data.get("day") == "date" and not data.get("date"):
            self.add_error("date", "Chọn ngày học.")
        if data.get("time") and data.get("end") and data["end"] <= data["time"]:
            self.add_error("end", "Giờ kết thúc phải sau giờ bắt đầu trong cùng ngày.")
        return data


class SlotForms(forms.BaseFormSet):
    def clean(self):
        if any(self.errors):
            return
        seen = {}
        for row in self.cleaned_data:
            if not row or row.get("DELETE"):
                continue
            day = row["date"].isoformat() if row["day"] == "date" else row["day"]
            key = (day, row["time"].strftime("%H:%M"))
            if key in seen:
                raise forms.ValidationError("Ngày và giờ học bị trùng.")
            seen[key] = row["end"].strftime("%H:%M")
        self.slots = [{"day": day, "time": hour, "end": end}
                      for (day, hour), end in sorted(seen.items())]

    def apply(self, room):
        room.slots = self.slots
        labels = []
        for slot in self.slots:
            day = slot["day"]
            label = DAYS[int(day)] if len(day) == 1 else "/".join(reversed(day.split("-")))
            labels.append(label + " · " + slot["time"] + "–" + slot["end"])
        room.schedule = "  /  ".join(labels)


Schedule = forms.formset_factory(SlotForm, formset=SlotForms, extra=0, can_delete=True,
                                max_num=100, validate_max=True)
