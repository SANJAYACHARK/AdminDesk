from django.contrib import admin
from .models import Course, Subject


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):

    list_display = [
        'name',
        'total_semesters',
        'is_active'
    ]

    list_filter = [
        'is_active'
    ]

    search_fields = [
        'name'
    ]


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):

    list_display = [
        'subject_name',
        'course',
        'semester',
        'is_active'
    ]

    list_filter = [
        'course',
        'semester',
        'is_active'
    ]

    search_fields = [
        'subject_name'
    ]