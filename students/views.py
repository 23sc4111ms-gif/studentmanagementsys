from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import StudentForm, TeacherForm
from .models import Student, Teacher


def home(request):
    context = {
        "student_count": Student.objects.count(),
        "teacher_count": Teacher.objects.count(),
        "course_count": Student.objects.values("course").distinct().count(),
        "department_count": Teacher.objects.values("department").distinct().count(),
    }
    return render(request, "home.html", context)


def about(request):
    return render(request, "about.html")


def _record_list(request, queryset, record_type, extra_context=None):
    paginator = Paginator(queryset, 10)
    page_obj = paginator.get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    context = {
        "page_obj": page_obj,
        "records": page_obj.object_list,
        "record_type": record_type,
        "is_teacher": record_type == "teacher",
        "query_string": params.urlencode(),
    }
    if extra_context:
        context.update(extra_context)
    return render(
        request,
        "student_list.html",
        context,
    )


def students_list(request):
    courses = (
        Student.objects.order_by("course")
        .values_list("course", flat=True)
        .distinct()
    )
    course_filter = request.GET.get("course", "").strip()
    search_query = request.GET.get("q", "").strip()
    students = Student.objects.order_by("pk")
    if course_filter:
        students = students.filter(course=course_filter)
    if search_query:
        students = students.filter(
            Q(student_id__icontains=search_query)
            | Q(first_name__icontains=search_query)
            | Q(middle_name__icontains=search_query)
            | Q(last_name__icontains=search_query)
            | Q(email__icontains=search_query)
            | Q(course__icontains=search_query)
        )

    return _record_list(
        request,
        students,
        "student",
        {
            "courses": courses,
            "course_filter": course_filter,
            "search_query": search_query,
        },
    )


def teachers_list(request):
    departments = (
        Teacher.objects.order_by("department")
        .values_list("department", flat=True)
        .distinct()
    )
    department_filter = request.GET.get("department", "").strip()
    search_query = request.GET.get("q", "").strip()
    teachers = Teacher.objects.order_by("pk")
    if department_filter:
        teachers = teachers.filter(department=department_filter)
    if search_query:
        teachers = teachers.filter(
            Q(teacher_id__icontains=search_query)
            | Q(first_name__icontains=search_query)
            | Q(middle_name__icontains=search_query)
            | Q(last_name__icontains=search_query)
            | Q(email__icontains=search_query)
            | Q(department__icontains=search_query)
        )

    return _record_list(
        request,
        teachers,
        "teacher",
        {
            "departments": departments,
            "department_filter": department_filter,
            "search_query": search_query,
        },
    )


def _record_form(request, form_class, model, pk, record_type):
    instance = get_object_or_404(model, pk=pk) if pk is not None else None
    if request.method == "POST":
        form = form_class(request.POST, instance=instance)
        if form.is_valid():
            form.save()
            action = "updated" if instance is not None else "added"
            messages.success(
                request,
                f"{record_type.title()} {action} successfully.",
            )
            return redirect("teachers_list" if record_type == "teacher" else "students_list")
        messages.error(
            request,
            "Please correct the validation errors below.",
        )
    else:
        form = form_class(instance=instance)

    return render(
        request,
        "student_form.html",
        {
            "form": form,
            "record_type": record_type,
            "is_edit": instance is not None,
        },
    )


def add_student(request):
    return _record_form(request, StudentForm, Student, None, "student")


def edit_student(request, pk):
    return _record_form(request, StudentForm, Student, pk, "student")


def add_teacher(request):
    return _record_form(request, TeacherForm, Teacher, None, "teacher")


def edit_teacher(request, pk):
    return _record_form(request, TeacherForm, Teacher, pk, "teacher")


def _delete_record(request, model, pk, record_type):
    record = get_object_or_404(model, pk=pk)
    if request.method == "POST":
        record.delete()
        messages.success(
            request,
            f"{record_type.title()} deleted successfully.",
        )
        return redirect("teachers_list" if record_type == "teacher" else "students_list")
    return render(
        request,
        "record_confirm_delete.html",
        {"record": record, "record_type": record_type},
    )


def delete_student(request, pk):
    return _delete_record(request, Student, pk, "student")


def delete_teacher(request, pk):
    return _delete_record(request, Teacher, pk, "teacher")
