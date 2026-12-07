from django import forms

from .models import Employee


class EmployeeForm(forms.ModelForm):
    class Meta:
        model = Employee
        fields = (
            'employee_id', 'full_name', 'email', 'department', 'job_title',
            'phone', 'hire_date', 'is_active',
        )
        widgets = {
            'hire_date': forms.DateInput(attrs={'type': 'date'}),
            'is_active': forms.CheckboxInput(),
        }
