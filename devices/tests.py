import ipaddress
from io import StringIO

from django.test import TestCase
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.db import IntegrityError, transaction
from django.urls import reverse
from .admin import DeviceAdmin
from .models import Device


class DeviceTestDataMixin:
    def make_device(self, **overrides):
        data = {
            'device_id': 'NP-001',
            'device_name': 'Core Router',
            'device_type': Device.DeviceType.ROUTER,
            'ip_address': '192.0.2.10',
            'location': 'Main Office',
        }
        data.update(overrides)
        return Device.objects.create(**data)


class DeviceModelTests(DeviceTestDataMixin, TestCase):
    def test_status_defaults_to_online(self):
        device = self.make_device()

        self.assertEqual(device.status, Device.Status.ONLINE)

    def test_device_id_must_be_unique(self):
        self.make_device()

        with self.assertRaises(IntegrityError), transaction.atomic():
            self.make_device(device_name='Duplicate ID Device')

    def test_string_representation_includes_id_and_name(self):
        device = self.make_device()

        self.assertEqual(str(device), 'NP-001 - Core Router')


class DeviceAdminTests(DeviceTestDataMixin, TestCase):
    def test_device_is_registered_with_expected_admin_options(self):
        self.assertIn(Device, admin.site._registry)
        device_admin = admin.site._registry[Device]

        self.assertIsInstance(device_admin, DeviceAdmin)
        self.assertEqual(
            device_admin.list_display,
            (
                'device_id',
                'device_name',
                'device_type',
                'ip_address',
                'status',
                'location',
            ),
        )
        self.assertEqual(
            device_admin.search_fields,
            ('device_id', 'device_name', 'ip_address'),
        )
        self.assertEqual(device_admin.list_filter, ('device_type', 'status'))
        self.assertEqual(device_admin.ordering, ('device_id',))

    def test_admin_search_and_type_status_filters(self):
        self.make_device()
        self.make_device(
            device_id='NP-002',
            device_name='Offline Access Switch',
            device_type=Device.DeviceType.SWITCH,
            ip_address='192.0.2.11',
            status=Device.Status.OFFLINE,
        )
        user = get_user_model().objects.create_superuser(
            username='admin-test',
            email='admin-test@example.com',
            password='test-only-password',
        )
        self.client.force_login(user)
        changelist_url = reverse('admin:devices_device_changelist')

        search_response = self.client.get(changelist_url, {'q': 'NP-002'})
        self.assertContains(search_response, 'Offline Access Switch')
        self.assertNotContains(search_response, 'Core Router')

        type_response = self.client.get(
            changelist_url,
            {'device_type__exact': Device.DeviceType.SWITCH},
        )
        self.assertContains(type_response, 'Offline Access Switch')
        self.assertNotContains(type_response, 'Core Router')

        status_response = self.client.get(
            changelist_url,
            {'status__exact': Device.Status.OFFLINE},
        )
        self.assertContains(status_response, 'Offline Access Switch')
        self.assertNotContains(status_response, 'Core Router')


class DevicePageTests(DeviceTestDataMixin, TestCase):
    def test_dashboard_shows_dynamic_device_and_location_counts(self):
        self.make_device()
        self.make_device(
            device_id='NP-002',
            device_name='Access Switch',
            device_type=Device.DeviceType.SWITCH,
            ip_address='192.0.2.11',
            location='Main Office',
            status=Device.Status.OFFLINE,
        )
        self.make_device(
            device_id='NP-003',
            device_name='Application Server',
            device_type=Device.DeviceType.SERVER,
            ip_address='192.0.2.12',
            location='Branch Office',
        )

        response = self.client.get(reverse('dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['total_devices'], 3)
        self.assertEqual(response.context['online_devices'], 2)
        self.assertEqual(response.context['offline_devices'], 1)
        self.assertEqual(response.context['location_count'], 2)

    def test_inventory_lists_devices_and_admin_add_link(self):
        device = self.make_device()

        response = self.client.get(reverse('device_list'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, device.device_id)
        self.assertContains(response, device.device_name)
        self.assertEqual(
            response.context['admin_add_url'],
            reverse('admin:devices_device_add'),
        )

    def test_search_matches_name_id_ip_or_location(self):
        self.make_device(
            device_id='NP-101',
            device_name='Edge Router',
            ip_address='198.51.100.10',
            location='North Campus',
        )
        self.make_device(
            device_id='NP-202',
            device_name='Database Server',
            device_type=Device.DeviceType.SERVER,
            ip_address='198.51.100.20',
            location='South Campus',
        )

        for query in ('Edge Router', 'NP-101', '198.51.100.10', 'North Campus'):
            with self.subTest(query=query):
                response = self.client.get(reverse('device_list'), {'q': query})
                self.assertEqual(
                    [device.device_id for device in response.context['devices']],
                    ['NP-101'],
                )

    def test_inventory_filters_by_device_type_and_status(self):
        self.make_device()
        self.make_device(
            device_id='NP-002',
            device_name='Offline Router',
            ip_address='192.0.2.11',
            status=Device.Status.OFFLINE,
        )
        self.make_device(
            device_id='NP-003',
            device_name='Online Server',
            device_type=Device.DeviceType.SERVER,
            ip_address='192.0.2.12',
        )

        response = self.client.get(
            reverse('device_list'),
            {'device_type': Device.DeviceType.ROUTER, 'status': Device.Status.OFFLINE},
        )

        self.assertEqual(
            [device.device_id for device in response.context['devices']],
            ['NP-002'],
        )
        self.assertContains(response, 'value="Router" selected')
        self.assertContains(response, 'value="Offline" selected')

    def test_inventory_empty_state_is_shown_without_changing_records(self):
        self.make_device()

        response = self.client.get(reverse('device_list'), {'q': 'not found'})

        self.assertContains(response, 'No devices match your filters')
        self.assertEqual(Device.objects.count(), 1)


class SeedDevicesCommandTests(DeviceTestDataMixin, TestCase):
    def run_seed_command(self):
        output = StringIO()
        call_command('seed_devices', stdout=output)
        return output.getvalue()

    def test_seed_command_is_idempotent_and_reports_counts(self):
        first_output = self.run_seed_command()
        second_output = self.run_seed_command()

        self.assertIn('Created: 15; Existing: 0; Current total: 15', first_output)
        self.assertIn('Created: 0; Existing: 15; Current total: 15', second_output)
        self.assertEqual(Device.objects.count(), 15)

    def test_seed_command_preserves_existing_matching_record(self):
        existing = self.make_device(
            device_id='NP-RTR-001',
            device_name='Learner Custom Router',
            device_type=Device.DeviceType.ROUTER,
            ip_address='192.0.2.99',
            status=Device.Status.OFFLINE,
            location='Custom Lab',
        )

        output = self.run_seed_command()

        existing.refresh_from_db()
        self.assertEqual(existing.device_name, 'Learner Custom Router')
        self.assertEqual(existing.ip_address, '192.0.2.99')
        self.assertEqual(existing.status, Device.Status.OFFLINE)
        self.assertEqual(existing.location, 'Custom Lab')
        self.assertIn('Created: 14; Existing: 1; Current total: 15', output)
        self.assertEqual(Device.objects.count(), 15)

    def test_seeded_counts_and_orm_filters(self):
        self.run_seed_command()
        devices = Device.objects.all()

        self.assertEqual(devices.count(), 15)
        self.assertEqual(devices.filter(status=Device.Status.ONLINE).count(), 11)
        self.assertEqual(devices.filter(status=Device.Status.OFFLINE).count(), 4)
        self.assertEqual(devices.filter(device_type=Device.DeviceType.ROUTER).count(), 5)
        self.assertEqual(devices.filter(device_type=Device.DeviceType.SWITCH).count(), 5)
        self.assertEqual(devices.filter(device_type=Device.DeviceType.SERVER).count(), 5)
        self.assertEqual(devices.filter(location='Chennai').count(), 3)
        self.assertEqual(devices.values('location').distinct().count(), 5)
        self.assertEqual(
            devices.filter(device_name__icontains='server').count(),
            5,
        )
        self.assertTrue(
            all(ipaddress.ip_address(value).is_private
                for value in devices.values_list('ip_address', flat=True))
        )
