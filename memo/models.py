from django.db import models
from django.conf import settings
from management.models import Course



MEMO_TYPE = [
    ('ALL', 'All'),
    ('DEPARTMENT', 'Department'),
    ('INDIVIDUAL', 'Individual'),
]

USER_TYPE = [
    ('student', 'Student'),
    ('teacher', 'Teacher'),
    ('both', 'Both'),
]

PRIORITY_CHOICES = [
    ('NORMAL', 'Normal'),
    ('URGENT', 'Urgent'),
]


# FIRST MODEL
class Memo(models.Model):

    title = models.CharField(max_length=200)

    message = models.TextField()

    memo_type = models.CharField(
        max_length=20,
        choices=MEMO_TYPE
    )

    target_role = models.CharField(
        max_length=20,
        choices=USER_TYPE
    )

    department = models.ForeignKey(
        Course,
        on_delete=models.SET_NULL,
        blank=True,
        null=True
    )

    individual_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        blank=True,
        null=True
    )

    priority = models.CharField(
        max_length=10,
        choices=PRIORITY_CHOICES,
        default='NORMAL'
    )

    attachment = models.FileField(
        upload_to='memo_attachments/',
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):

        if self.memo_type != 'DEPARTMENT':

            self.department = None

        super().save(*args, **kwargs)

    def __str__(self):

        return self.title

# SECOND MODEL
class MemoRead(models.Model):

    memo = models.ForeignKey(
        Memo,
        on_delete=models.CASCADE
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    is_read = models.BooleanField(default=False)

    read_at = models.DateTimeField(
        blank=True,
        null=True
    )

    def __str__(self):
        return f"{self.user.username} - {self.memo.title}"