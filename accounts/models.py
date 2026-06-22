from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone

class CustomUser(AbstractUser):

    ROLE_CHOICES = (
        ('student', 'Student'),
        ('teacher', 'Teacher'),
        ('admin', 'Admin'),
    )

    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES
    )

    full_name = models.CharField(max_length=100)

    email = models.EmailField(unique=True)

    phone = models.CharField(max_length=15)

    parent_phone = models.CharField(
        max_length=15,
        blank=True,
        null=True
    )

    gender = models.CharField(max_length=10)

    aadhar_number = models.CharField(max_length=20)

    username = models.CharField(
        max_length=50,
        unique=True
    )

    # NEW FIELD
    created_at = models.DateTimeField(
        auto_now_add=True
    )

    USERNAME_FIELD = 'username'

    REQUIRED_FIELDS = ['email']