from django.db import models
from students.models import Student

class Fee(models.Model):
    student = models.OneToOneField(Student, on_delete=models.CASCADE)
    total_fee = models.IntegerField()
    paid = models.IntegerField()
    balance = models.IntegerField()
    fine = models.IntegerField(default=0)