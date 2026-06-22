from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser

class CustomUserAdmin(UserAdmin):
    model = CustomUser

    fieldsets = UserAdmin.fieldsets + (
        ("Extra Info", {
            "fields": ("role", "full_name", "phone", "parent_phone", "gender", "aadhar_number"),
        }),
    )

admin.site.register(CustomUser, CustomUserAdmin)