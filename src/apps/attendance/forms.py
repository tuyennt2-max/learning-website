from django import forms

from .models import Attendance


class LessonPicker(forms.Form):
    day = forms.DateField(label="Ngày học", widget=forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}))
    start = forms.TimeField(label="Giờ bắt đầu", input_formats=["%H:%M"],
                            widget=forms.TimeInput(format="%H:%M", attrs={"type": "time"}))


class LessonRow(forms.Form):
    status = forms.ChoiceField(label="Điểm danh", required=False,
        choices=[("", "Chưa điểm danh"), *Attendance._meta.get_field("status").choices])
    score = forms.DecimalField(label="Điểm / 10", min_value=0, max_value=10, decimal_places=2,
                               required=False, widget=forms.NumberInput(attrs={"placeholder": "—"}))
    feedback = forms.CharField(label="Nhận xét riêng", required=False,
                               widget=forms.Textarea(attrs={"rows": 1, "placeholder": "Nhận xét riêng"}))
