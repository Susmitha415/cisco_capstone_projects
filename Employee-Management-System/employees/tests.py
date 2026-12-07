from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Employee


class EmployeeAuthenticationTests(TestCase):
	def test_employee_routes_require_login(self):
		employee = Employee.objects.create(
			employee_id='EMP-LOCKED', full_name='Private Record', email='private@example.test',
			department='People', job_title='Partner', hire_date=date(2024, 1, 1),
		)
		for url in (
			reverse('employee_list'),
			reverse('employee_create'),
			reverse('employee_update', args=[employee.pk]),
			reverse('employee_delete', args=[employee.pk]),
		):
			response = self.client.get(url)
			self.assertEqual(response.status_code, 302)
			self.assertIn(reverse('login'), response.url)

	def test_login_grants_access_to_directory(self):
		user = get_user_model().objects.create_user(username='manager', password='TestPass!934')
		self.assertTrue(self.client.login(username=user.username, password='TestPass!934'))
		self.assertEqual(self.client.get(reverse('employee_list')).status_code, 200)

	def test_login_page_has_no_registration_link(self):
		response = self.client.get(reverse('login'))
		self.assertEqual(response.status_code, 200)
		self.assertNotContains(response, 'Create account')


class EmployeeCrudTests(TestCase):
	def setUp(self):
		user = get_user_model().objects.create_user(username='manager', password='TestPass!934')
		self.client.force_login(user)

	def test_create_and_update_employee(self):
		response = self.client.post(reverse('employee_create'), {
			'employee_id': 'EMP-1001',
			'full_name': 'Avery Chen',
			'email': 'avery@example.test',
			'department': 'Operations',
			'job_title': 'People Analyst',
			'phone': '',
			'hire_date': '2025-03-10',
			'is_active': 'on',
		})
		self.assertRedirects(response, reverse('employee_list'))
		employee = Employee.objects.get(employee_id='EMP-1001')
		self.assertEqual(employee.full_name, 'Avery Chen')
		response = self.client.post(reverse('employee_update', args=[employee.pk]), {
			'employee_id': employee.employee_id,
			'full_name': 'Avery Chen',
			'email': employee.email,
			'department': 'Finance',
			'job_title': employee.job_title,
			'phone': '',
			'hire_date': date(2025, 3, 10).isoformat(),
			'is_active': 'on',
		})
		self.assertRedirects(response, reverse('employee_list'))
		employee.refresh_from_db()
		self.assertEqual(employee.department, 'Finance')

	def test_create_employee_and_search(self):
		response = self.client.post(reverse('employee_create'), {
			'employee_id': 'EMP-1003',
			'full_name': 'Morgan Patel',
			'email': 'morgan@example.test',
			'department': 'Design',
			'job_title': 'Product Designer',
			'phone': '555-0104',
			'hire_date': '2025-01-15',
			'is_active': 'on',
		})
		self.assertRedirects(response, reverse('employee_list'))
		response = self.client.get(reverse('employee_list'), {'q': 'Morgan'})
		self.assertContains(response, 'Morgan Patel')
		self.assertContains(response, 'EMP-1003')

	def test_search_filter_and_delete_requires_post(self):
		employee = Employee.objects.create(
			employee_id='EMP-1002', full_name='Jordan Lee', email='jordan@example.test',
			department='Engineering', job_title='Engineer', hire_date=date(2024, 6, 1),
		)
		response = self.client.get(reverse('employee_list'), {'q': 'Jordan', 'department': 'Engineering'})
		self.assertContains(response, 'Jordan Lee')
		delete_url = reverse('employee_delete', args=[employee.pk])
		self.assertEqual(self.client.get(delete_url).status_code, 200)
		self.assertTrue(Employee.objects.filter(pk=employee.pk).exists())
		self.assertRedirects(self.client.post(delete_url), reverse('employee_list'))
		self.assertFalse(Employee.objects.filter(pk=employee.pk).exists())

	def test_post_requires_csrf_token(self):
		csrf_client = self.client_class(enforce_csrf_checks=True)
		user = get_user_model().objects.get(username='manager')
		csrf_client.force_login(user)
		response = csrf_client.post(reverse('employee_create'), {})
		self.assertEqual(response.status_code, 403)
