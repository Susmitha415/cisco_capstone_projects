from django.contrib import admin
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .models import Device


class DeviceModelTests(TestCase):
    def setUp(self):
        self.device = Device.objects.create(
            device_id='RTR-TEST', device_name='Test Router', device_type='Router',
            ip_address='192.168.100.10', status='Online', location='Chennai',
        )

    def test_defaults_and_str(self):
        device = Device.objects.create(
            device_id='SW-TEST', device_name='Test Switch', device_type='Switch',
            ip_address='192.168.100.11', location='Bengaluru',
        )
        self.assertEqual(device.status, 'Online')
        self.assertEqual(str(self.device), 'RTR-TEST - Test Router')

    def test_duplicate_device_id(self):
        with self.assertRaises(Exception):
            Device.objects.create(
                device_id='RTR-TEST', device_name='Duplicate', device_type='Router',
                ip_address='192.168.100.12', status='Offline', location='Mumbai',
            )

    def test_device_is_registered_in_admin(self):
        self.assertIn(Device, admin.site._registry)


class DashboardTests(TestCase):
    def setUp(self):
        Device.objects.create(device_id='RTR-1', device_name='Router One', device_type='Router', ip_address='192.168.1.1', status='Online', location='Chennai')
        Device.objects.create(device_id='SW-1', device_name='Switch One', device_type='Switch', ip_address='192.168.1.2', status='Offline', location='Bengaluru')

    def test_dashboard_counts(self):
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['total_devices'], 2)
        self.assertEqual(response.context['online_devices'], 1)
        self.assertEqual(response.context['offline_devices'], 1)
        self.assertEqual(response.context['location_count'], 2)

    def test_inventory_search_filters_and_empty_state(self):
        response = self.client.get(reverse('device_list'), {'search': 'Router'})
        self.assertContains(response, 'RTR-1')
        response = self.client.get(reverse('device_list'), {'status': 'Offline', 'device_type': 'Switch'})
        self.assertContains(response, 'SW-1')
        response = self.client.get(reverse('device_list'), {'search': 'NoSuchDevice'})
        self.assertContains(response, 'No devices match')


class SeedTests(TestCase):
    def test_seed_is_idempotent_and_preserves_existing_record(self):
        Device.objects.create(device_id='LEARNER-1', device_name='Learner Record', device_type='Server', ip_address='10.0.0.1', status='Online', location='Chennai')
        call_command('seed_devices')
        call_command('seed_devices')
        self.assertEqual(Device.objects.count(), 16)
        self.assertTrue(Device.objects.filter(device_id='LEARNER-1').exists())
