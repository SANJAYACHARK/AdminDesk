from django.db import models
from django.conf import settings
from management.models import Course

class Teacher(models.Model):

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    lecturer_id = models.CharField(
        max_length=50
    )

    department = models.ForeignKey(

        Course,

        on_delete=models.CASCADE
    )

    salary = models.IntegerField()

    def __str__(self):

        return self.user.username