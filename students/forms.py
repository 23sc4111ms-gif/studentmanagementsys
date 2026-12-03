from django import forms

from .models import Student, Teacher


class PersonRecordForm(forms.ModelForm):
    def clean(self):
        cleaned_data = super().clean()
        if self.errors:
            return cleaned_data

        lookup = {}
        for name in self.fields:
            value = cleaned_data[name]
            if isinstance(value, str):
                lookup[f"{name}__iexact"] = value
            else:
                lookup[name] = value

        duplicates = self._meta.model._default_manager.filter(**lookup)
        if self.instance.pk is not None:
            duplicates = duplicates.exclude(pk=self.instance.pk)

        if duplicates.exists():
            raise forms.ValidationError(
                "A record with the same details already exists."
            )
        return cleaned_data

    def clean_email(self):
        email = self.cleaned_data.get("email")
        if not email:
            return None
        email = email.strip().lower()
        existing = self._meta.model._default_manager.filter(email__iexact=email)
        if self.instance.pk is not None:
            existing = existing.exclude(pk=self.instance.pk)
        if existing.exists():
            raise forms.ValidationError("A record with this email already exists.")
        return email

    def clean_middle_name(self):
        return self.cleaned_data.get("middle_name") or None


class StudentForm(PersonRecordForm):
    class Meta:
        model = Student
        fields = [
            "first_name",
            "middle_name",
            "last_name",
            "email",
            "course",
            "year_level",
        ]


class TeacherForm(PersonRecordForm):
    class Meta:
        model = Teacher
        fields = ["first_name", "middle_name", "last_name", "email", "department"]
