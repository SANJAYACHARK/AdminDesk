from django.contrib import admin
from .models import Student

class StudentAdmin(admin.ModelAdmin):
    def save_model(self, request, obj, form, change):
        obj.full_clean()   #  IMPORTANT
        super().save_model(request, obj, form, change)

admin.site.register(Student, StudentAdmin)