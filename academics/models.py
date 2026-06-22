from django.db import models
from students.models import Student

# Create your models here.
class Marks(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    subject = models.CharField(max_length=50)
    ia1 = models.IntegerField()
    ia2 = models.IntegerField()
    updated_by = models.CharField(max_length=100, blank=True, null=True)

    @property
    def avg(self):
        return (self.ia1 + self.ia2) / 2 if self.ia1 is not None and self.ia2 is not None else 0

    def __str__(self):
        return f"{self.student} - {self.subject}"

    
class Attendance(models.Model):

    student = models.ForeignKey('students.Student', on_delete=models.CASCADE)
    subject = models.CharField(max_length=100)

    total_classes = models.IntegerField(default=0)
    attended_classes = models.IntegerField(default=0)

    percentage = models.IntegerField(default=0)

    updated_by = models.CharField(max_length=100, blank=True, null=True)

    def save(self, *args, **kwargs):
        if self.total_classes > 0:
            self.percentage = round(
                (self.attended_classes / self.total_classes) * 100
            )
        else:
            self.percentage = 0

        super().save(*args, **kwargs)

    def __str__(self):

        return f"{self.student} - {self.subject}"

class Timetable(models.Model):
    department = models.CharField(max_length=50)
    day = models.CharField(max_length=20)
    subject = models.CharField(max_length=50)
    time = models.CharField(max_length=20)