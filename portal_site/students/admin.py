from django.contrib import admin
from .models import Course, Department, Registration, Result, Student

admin.site.register(Department)
admin.site.register(Registration)


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("code", "title", "units", "level", "semester", "department")
    list_filter = ("level", "semester", "department")
    search_fields = ("code", "title")


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("matric_no", "user", "department", "level")
    search_fields = ("matric_no", "user__first_name", "user__last_name")


@admin.register(Result)
class ResultAdmin(admin.ModelAdmin):
    list_display = ("student", "course", "session", "semester", "score")
    list_filter = ("session", "semester")
    search_fields = ("student__matric_no", "course__code")
