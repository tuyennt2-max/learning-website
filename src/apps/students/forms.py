from django import forms

from .models import Student, normalize_name


DUPLICATE_NAME = "Họ tên này đã tồn tại. Hãy chọn tài khoản có sẵn để ghi danh."


class StudentNameField(forms.CharField):
    default_error_messages = {"duplicate_name": DUPLICATE_NAME}

    def __init__(self, **kwargs):
        super().__init__(label="Họ và tên", max_length=150, **kwargs)

    def to_python(self, value):
        return normalize_name(super().to_python(value))

    def validate(self, value):
        super().validate(value)
        if not any(c.isalpha() for c in value):
            raise forms.ValidationError("Vui lòng nhập họ và tên học sinh.")
        if Student.objects.filter(full_name__iexact=value).exists():
            raise forms.ValidationError(self.error_messages["duplicate_name"], code="duplicate_name")


class NewStudentForm(forms.Form):
    full_name = StudentNameField(widget=forms.TextInput(attrs={
        "placeholder": "Ví dụ: Nguyễn Minh Anh", "autocomplete": "off",
    }))


class ProfileForm(forms.ModelForm):
    parent_phone = forms.CharField(label="Số điện thoại phụ huynh", max_length=20, required=False)
    internal_notes = forms.CharField(label="Ghi chú nội bộ", required=False,
                                     widget=forms.Textarea(attrs={"rows": 3}))

    class Meta:
        model = Student
        fields = ("full_name", "birth_date", "school", "school_class", "phone")
        labels = {"full_name": "Họ và tên", "birth_date": "Ngày sinh", "school": "Trường",
                  "school_class": "Lớp tại trường", "phone": "Số điện thoại học sinh"}
        widgets = {"birth_date": forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"})}

    def clean_full_name(self):
        name = normalize_name(self.cleaned_data["full_name"])
        if not any(c.isalpha() for c in name):
            raise forms.ValidationError("Vui lòng nhập họ tên.")
        if Student.objects.filter(full_name__iexact=name).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError(DUPLICATE_NAME)
        return name
