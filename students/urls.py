from django.urls import path

from . import views

urlpatterns = [
    path("", views.students_list, name="students_index"),
    path("home/", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("list/", views.students_list, name="students_list"),
    path("add/", views.add_student, name="add_student"),
    path("<int:pk>/edit/", views.edit_student, name="edit_student"),
    path("<int:pk>/delete/", views.delete_student, name="delete_student"),
    path("teachers/", views.teachers_list, name="teachers_list"),
    path("teachers/add/", views.add_teacher, name="add_teacher"),
    path("teachers/<int:pk>/edit/", views.edit_teacher, name="edit_teacher"),
    path("teachers/<int:pk>/delete/", views.delete_teacher, name="delete_teacher"),
]
