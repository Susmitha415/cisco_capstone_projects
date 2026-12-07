from django.db import models


class Employee(models.Model):
	employee_id = models.CharField(max_length=20, unique=True)
	full_name = models.CharField(max_length=120)
	email = models.EmailField(unique=True)
	department = models.CharField(max_length=80)
	job_title = models.CharField(max_length=100)
	phone = models.CharField(max_length=30, blank=True)
	hire_date = models.DateField()
	is_active = models.BooleanField(default=True)
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		ordering = ('employee_id',)

	def __str__(self):
		return f'{self.employee_id} - {self.full_name}'

# Create your models here.
