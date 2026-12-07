from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import EmployeeForm
from .models import Employee


@login_required
def employee_list(request):
	employees = Employee.objects.all()
	query = request.GET.get('q', '').strip()
	department = request.GET.get('department', '').strip()
	status = request.GET.get('status', '').strip()
	if query:
		employees = employees.filter(
			Q(employee_id__icontains=query) | Q(full_name__icontains=query) | Q(email__icontains=query)
		)
	if department:
		employees = employees.filter(department=department)
	if status == 'active':
		employees = employees.filter(is_active=True)
	elif status == 'inactive':
		employees = employees.filter(is_active=False)
	context = {
		'employees': employees,
		'query': query,
		'selected_department': department,
		'selected_status': status,
		'departments': Employee.objects.order_by().values_list('department', flat=True).distinct(),
		'total_count': Employee.objects.count(),
		'active_count': Employee.objects.filter(is_active=True).count(),
		'inactive_count': Employee.objects.filter(is_active=False).count(),
	}
	return render(request, 'employees/employee_list.html', context)


@login_required
def employee_create(request):
	form = EmployeeForm(request.POST or None)
	if request.method == 'POST' and form.is_valid():
		form.save()
		return redirect('employee_list')
	return render(request, 'employees/employee_form.html', {'form': form, 'page_title': 'Add employee'})


@login_required
def employee_update(request, pk):
	employee = get_object_or_404(Employee, pk=pk)
	form = EmployeeForm(request.POST or None, instance=employee)
	if request.method == 'POST' and form.is_valid():
		form.save()
		return redirect('employee_list')
	return render(request, 'employees/employee_form.html', {'form': form, 'page_title': 'Edit employee'})


@login_required
def employee_delete(request, pk):
	employee = get_object_or_404(Employee, pk=pk)
	if request.method == 'POST':
		employee.delete()
		return redirect('employee_list')
	return render(request, 'employees/employee_confirm_delete.html', {'employee': employee})

# Create your views here.
