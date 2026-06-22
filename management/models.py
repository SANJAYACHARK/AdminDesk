from django.db import models


class Course(models.Model):

    name = models.CharField(max_length=100)

    total_semesters = models.IntegerField()

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):

        return self.name


class Subject(models.Model):

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE
    )

    semester = models.IntegerField()

    subject_name = models.CharField(max_length=200)

    subject_code = models.CharField(
        max_length=50,
        blank=True,
        null=True
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):

        return f"{self.course.name} - Sem {self.semester} - {self.subject_name}"
    
class Department(models.Model):

    name = models.CharField(max_length=100)

    def __str__(self):

        return self.name