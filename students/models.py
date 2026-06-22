from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from management.models import Course


class Student(models.Model):

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    reg_no = models.CharField(max_length=50)

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE
    )

    semester = models.IntegerField()

    def clean(self):

        # Dynamic semester validation
        if self.semester > self.course.total_semesters:

            raise ValidationError(

                f"{self.course.name} has only "
                f"{self.course.total_semesters} semesters."
            )

    def __str__(self):

        return self.user.username


class ChatHistory(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    question = models.TextField()

    answer = models.TextField()

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:

        ordering = ['created_at']

    def __str__(self):

        return self.user.username