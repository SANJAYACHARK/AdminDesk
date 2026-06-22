from django import forms
from .models import Student
from management.models import Course


class StudentForm(forms.ModelForm):

    class Meta:

        model = Student

        fields = [
            'reg_no',
            'course',
            'semester'
        ]