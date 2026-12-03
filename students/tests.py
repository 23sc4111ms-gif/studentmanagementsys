from django.contrib import admin
from django.test import TestCase
from django.urls import reverse

from .forms import StudentForm, TeacherForm
from .models import Student, Teacher


class StudentModelAndFormTests(TestCase):
    def test_student_id_is_generated_and_names_are_combined(self):
        student = Student.objects.create(
            first_name="Jo",
            middle_name="Anne",
            last_name="Smith",
            course="BSIT",
            year_level=1,
        )

        self.assertRegex(student.student_id, r"^\d{2}-SC-\d{4}$")
        self.assertEqual(student.full_name, "Jo Anne Smith")

    def test_optional_middle_name_and_email_are_stored_as_null(self):
        form = StudentForm(
            data={
                "first_name": "Jo",
                "middle_name": "",
                "last_name": "Smith",
                "email": "",
                "course": "BSIT",
                "year_level": 1,
            }
        )

        self.assertTrue(form.is_valid(), form.errors)
        student = form.save()
        self.assertIsNone(student.middle_name)
        self.assertIsNone(student.email)
        self.assertEqual(student.full_name, "Jo Smith")

    def test_direct_model_save_normalizes_blank_middle_name_and_email(self):
        student = Student.objects.create(
            first_name="Jo",
            middle_name="",
            last_name="Smith",
            email="",
            course="BSIT",
            year_level=1,
        )

        self.assertIsNone(student.middle_name)
        self.assertIsNone(student.email)

    def test_name_minimum_lengths_are_validated(self):
        form = StudentForm(
            data={
                "first_name": "A",
                "middle_name": "",
                "last_name": "Li",
                "email": "",
                "course": "BSIT",
                "year_level": 1,
            }
        )

        self.assertFalse(form.is_valid())
        self.assertIn("first_name", form.errors)
        self.assertIn("last_name", form.errors)

    def test_year_level_range_is_validated(self):
        for invalid_year in (0, -1, 7):
            form = StudentForm(
                data={
                    "first_name": "Jo",
                    "middle_name": "",
                    "last_name": "Smith",
                    "email": "",
                    "course": "BSIT",
                    "year_level": invalid_year,
                }
            )
            self.assertFalse(form.is_valid())
            self.assertIn("year_level", form.errors)

    def test_email_must_be_unique_case_insensitively_when_provided(self):
        Student.objects.create(
            first_name="Jo",
            last_name="Smith",
            email="jo@example.com",
            course="BSIT",
            year_level=1,
        )
        form = StudentForm(
            data={
                "first_name": "Al",
                "middle_name": "",
                "last_name": "Brown",
                "email": "JO@EXAMPLE.COM",
                "course": "BSCS",
                "year_level": 2,
            }
        )

        self.assertFalse(form.is_valid())
        self.assertIn("email", form.errors)

    def test_case_insensitive_duplicate_teacher_is_rejected(self):
        Teacher.objects.create(
            first_name="Jo",
            last_name="Smith",
            department="Science",
        )
        form = TeacherForm(
            data={
                "first_name": "jo",
                "middle_name": "",
                "last_name": "SMITH",
                "email": "",
                "department": "science",
            }
        )

        self.assertFalse(form.is_valid())
        self.assertIn("__all__", form.errors)

    def test_models_are_registered_in_admin(self):
        self.assertIn(Student, admin.site._registry)
        self.assertIn(Teacher, admin.site._registry)


class RecordViewsTests(TestCase):
    def test_root_redirects_to_home_and_pages_render_styled_templates(self):
        Student.objects.create(
            first_name="Jo",
            last_name="Smith",
            course="BSIT",
            year_level=2,
        )
        Teacher.objects.create(
            first_name="Al",
            last_name="Brown",
            department="IT",
        )

        root_response = self.client.get(reverse("root"))
        self.assertRedirects(root_response, reverse("home"))

        home_response = self.client.get(reverse("home"))
        self.assertEqual(home_response.status_code, 200)
        self.assertContains(home_response, "Campus Records Dashboard")
        self.assertEqual(home_response.context["student_count"], 1)
        self.assertEqual(home_response.context["teacher_count"], 1)

        about_response = self.client.get(reverse("about"))
        self.assertEqual(about_response.status_code, 200)
        self.assertContains(about_response, "About Campus Records")

    def test_student_form_renders_with_crispy_bootstrap(self):
        response = self.client.get(reverse("add_student"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "form-control")

    def test_invalid_student_form_shows_validation_notification(self):
        response = self.client.post(
            reverse("add_student"),
            {
                "first_name": "A",
                "middle_name": "",
                "last_name": "Li",
                "email": "",
                "course": "BSIT",
                "year_level": 1,
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Please correct the validation errors below.")
        self.assertIn("first_name", response.context["form"].errors)

    def test_exact_and_case_insensitive_duplicate_student_rejected(self):
        student = Student.objects.create(
            first_name="Jo",
            last_name="Smith",
            course="BSIT",
            year_level=1,
        )
        data = {
            "first_name": "Jo",
            "middle_name": "",
            "last_name": "Smith",
            "email": "",
            "course": "BSIT",
            "year_level": 1,
        }

        edit_response = self.client.post(
            reverse("edit_student", args=[student.pk]),
            data,
        )
        self.assertRedirects(edit_response, reverse("students_list"))

        duplicate_response = self.client.post(
            reverse("add_student"),
            {**data, "first_name": "jo", "course": "bsit"},
        )
        self.assertEqual(duplicate_response.status_code, 200)
        self.assertContains(
            duplicate_response,
            "A record with the same details already exists.",
        )
        self.assertEqual(Student.objects.count(), 1)

        data["course"] = "BSCS"
        distinct_response = self.client.post(reverse("add_student"), data)
        self.assertRedirects(distinct_response, reverse("students_list"))
        self.assertEqual(Student.objects.count(), 2)

    def test_student_crud_and_generated_identifier(self):
        create_response = self.client.post(
            reverse("add_student"),
            {
                "first_name": "Jo",
                "middle_name": "",
                "last_name": "Smith",
                "email": "",
                "course": "BSIT",
                "year_level": 1,
            },
        )
        self.assertEqual(create_response.status_code, 302)
        self.assertEqual(create_response["Location"], reverse("students_list"))
        list_response = self.client.get(create_response["Location"])
        self.assertContains(list_response, "Student added successfully.")
        student = Student.objects.get()
        original_student_id = student.student_id
        self.assertRegex(original_student_id, r"^\d{2}-SC-\d{4}$")

        edit_response = self.client.post(
            reverse("edit_student", args=[student.pk]),
            {
                "first_name": "Al",
                "middle_name": "",
                "last_name": "Brown",
                "email": "",
                "course": "BSCS",
                "year_level": 2,
            },
        )
        self.assertRedirects(edit_response, reverse("students_list"))
        student.refresh_from_db()
        self.assertEqual(student.student_id, original_student_id)
        self.assertEqual(student.course, "BSCS")

        confirm_response = self.client.get(
            reverse("delete_student", args=[student.pk])
        )
        self.assertEqual(confirm_response.status_code, 200)
        self.assertContains(confirm_response, original_student_id)
        self.assertContains(confirm_response, "BSCS")

        delete_response = self.client.post(
            reverse("delete_student", args=[student.pk])
        )
        self.assertRedirects(delete_response, reverse("students_list"))
        self.assertFalse(Student.objects.exists())

    def test_student_list_filters_searches_and_paginates_ten_records(self):
        for index in range(12):
            Student.objects.create(
                first_name="Jo" if index < 11 else "Maria",
                last_name=f"Smith{index}",
                course="BSIT" if index < 11 else "BSCS",
                year_level=1,
            )

        response = self.client.get(reverse("students_list"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["records"]), 10)
        self.assertEqual(response.context["page_obj"].paginator.count, 12)

        response = self.client.get(reverse("students_list"), {"course": "BSCS"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["page_obj"].paginator.count, 1)
        self.assertEqual(response.context["records"][0].course, "BSCS")

        search_response = self.client.get(reverse("students_list"), {"q": "Maria"})
        self.assertEqual(search_response.status_code, 200)
        self.assertEqual(search_response.context["page_obj"].paginator.count, 1)
        self.assertEqual(search_response.context["records"][0].first_name, "Maria")

    def test_teacher_crud_filter_search_and_generated_identifier(self):
        create_response = self.client.post(
            reverse("add_teacher"),
            {
                "first_name": "Jo",
                "middle_name": "",
                "last_name": "Smith",
                "email": "",
                "department": "Science",
            },
        )
        self.assertRedirects(create_response, reverse("teachers_list"))
        teacher = Teacher.objects.get()
        self.assertRegex(teacher.teacher_id, r"^\d{2}-TC-\d{4}$")

        Teacher.objects.create(
            first_name="Elena",
            last_name="Cruz",
            department="Math",
        )

        dept_response = self.client.get(
            reverse("teachers_list"), {"department": "Math"}
        )
        self.assertEqual(dept_response.status_code, 200)
        self.assertEqual(dept_response.context["page_obj"].paginator.count, 1)
        self.assertEqual(dept_response.context["records"][0].department, "Math")

        search_response = self.client.get(reverse("teachers_list"), {"q": "Elena"})
        self.assertEqual(search_response.status_code, 200)
        self.assertEqual(search_response.context["page_obj"].paginator.count, 1)

        edit_response = self.client.post(
            reverse("edit_teacher", args=[teacher.pk]),
            {
                "first_name": "Al",
                "middle_name": "",
                "last_name": "Brown",
                "email": "",
                "department": "Arts",
            },
        )
        self.assertRedirects(edit_response, reverse("teachers_list"))
        teacher.refresh_from_db()
        self.assertEqual(teacher.department, "Arts")

        delete_response = self.client.post(
            reverse("delete_teacher", args=[teacher.pk])
        )
        self.assertRedirects(delete_response, reverse("teachers_list"))
        self.assertEqual(Teacher.objects.count(), 1)

