from django.contrib import admin

from .models import Student, Teacher


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("student_id", "full_name", "email", "course", "year_level")
    search_fields = ("student_id", "first_name", "middle_name", "last_name", "email", "course")
    list_filter = ("course", "year_level")
    ordering = ("student_id",)


@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ("teacher_id", "full_name", "email", "department")
    search_fields = ("teacher_id", "first_name", "middle_name", "last_name", "email", "department")
    list_filter = ("department",)
    ordering = ("teacher_id",)

