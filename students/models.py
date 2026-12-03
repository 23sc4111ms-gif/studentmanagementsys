from datetime import date

from django.core.validators import MaxValueValidator, MinLengthValidator, MinValueValidator
from django.db import models


def _next_identifier(model, field_name, category):
    prefix = f"{date.today():%y}-{category}-"
    identifiers = model.objects.filter(
        **{f"{field_name}__startswith": prefix}
    ).values_list(field_name, flat=True)
    sequence = max(
        (
            int(suffix)
            for identifier in identifiers
            if (suffix := identifier.rsplit("-", 1)[-1]).isdigit()
        ),
        default=0,
    ) + 1
    return f"{prefix}{sequence:04d}"


class PersonRecord(models.Model):
    first_name = models.CharField(max_length=100, validators=[MinLengthValidator(2)])
    middle_name = models.CharField(max_length=100, blank=True, null=True)
    last_name = models.CharField(max_length=100, validators=[MinLengthValidator(3)])
    email = models.EmailField(blank=True, null=True, unique=True)

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        if not self.middle_name:
            self.middle_name = None
        if not self.email:
            self.email = None
        super().save(*args, **kwargs)

    @property
    def full_name(self):
        return " ".join(
            name for name in (self.first_name, self.middle_name, self.last_name) if name
        )

    def __str__(self):
        return self.full_name


class Student(PersonRecord):
    student_id = models.CharField(max_length=20, unique=True, blank=True)
    course = models.CharField(max_length=100)
    year_level = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(6)]
    )

    def save(self, *args, **kwargs):
        if not self.student_id:
            self.student_id = _next_identifier(Student, "student_id", "SC")
        super().save(*args, **kwargs)


class Teacher(PersonRecord):
    teacher_id = models.CharField(max_length=20, unique=True, blank=True)
    department = models.CharField(max_length=100)

    def save(self, *args, **kwargs):
        if not self.teacher_id:
            self.teacher_id = _next_identifier(Teacher, "teacher_id", "TC")
        super().save(*args, **kwargs)
