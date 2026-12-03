from django.core.management.base import BaseCommand

from devices.models import Device


SEED_DEVICES = (
    {
        'device_id': 'NP-RTR-001',
        'device_name': 'Chennai Core Edge Router',
        'device_type': Device.DeviceType.ROUTER,
        'ip_address': '10.20.1.1',
        'status': Device.Status.ONLINE,
        'location': 'Chennai',
    },
    {
        'device_id': 'NP-RTR-002',
        'device_name': 'Bengaluru WAN Gateway Router',
        'device_type': Device.DeviceType.ROUTER,
        'ip_address': '10.20.2.1',
        'status': Device.Status.ONLINE,
        'location': 'Bengaluru',
    },
    {
        'device_id': 'NP-RTR-003',
        'device_name': 'Hyderabad Branch Router',
        'device_type': Device.DeviceType.ROUTER,
        'ip_address': '10.20.3.1',
        'status': Device.Status.OFFLINE,
        'location': 'Hyderabad',
    },
    {
        'device_id': 'NP-RTR-004',
        'device_name': 'Coimbatore Distribution Router',
        'device_type': Device.DeviceType.ROUTER,
        'ip_address': '10.20.4.1',
        'status': Device.Status.ONLINE,
        'location': 'Coimbatore',
    },
    {
        'device_id': 'NP-RTR-005',
        'device_name': 'Mumbai Internet Edge Router',
        'device_type': Device.DeviceType.ROUTER,
        'ip_address': '10.20.5.1',
        'status': Device.Status.ONLINE,
        'location': 'Mumbai',
    },
    {
        'device_id': 'NP-SW-006',
        'device_name': 'Chennai Core Aggregation Switch',
        'device_type': Device.DeviceType.SWITCH,
        'ip_address': '10.20.1.2',
        'status': Device.Status.ONLINE,
        'location': 'Chennai',
    },
    {
        'device_id': 'NP-SW-007',
        'device_name': 'Bengaluru Campus Access Switch',
        'device_type': Device.DeviceType.SWITCH,
        'ip_address': '10.20.2.2',
        'status': Device.Status.ONLINE,
        'location': 'Bengaluru',
    },
    {
        'device_id': 'NP-SW-008',
        'device_name': 'Hyderabad Data Center Leaf Switch',
        'device_type': Device.DeviceType.SWITCH,
        'ip_address': '10.20.3.2',
        'status': Device.Status.OFFLINE,
        'location': 'Hyderabad',
    },
    {
        'device_id': 'NP-SW-009',
        'device_name': 'Coimbatore Campus Access Switch',
        'device_type': Device.DeviceType.SWITCH,
        'ip_address': '10.20.4.2',
        'status': Device.Status.ONLINE,
        'location': 'Coimbatore',
    },
    {
        'device_id': 'NP-SW-010',
        'device_name': 'Mumbai Core Distribution Switch',
        'device_type': Device.DeviceType.SWITCH,
        'ip_address': '10.20.5.2',
        'status': Device.Status.ONLINE,
        'location': 'Mumbai',
    },
    {
        'device_id': 'NP-SRV-011',
        'device_name': 'Chennai DNS Server',
        'device_type': Device.DeviceType.SERVER,
        'ip_address': '10.20.1.10',
        'status': Device.Status.ONLINE,
        'location': 'Chennai',
    },
    {
        'device_id': 'NP-SRV-012',
        'device_name': 'Bengaluru Network Monitoring Server',
        'device_type': Device.DeviceType.SERVER,
        'ip_address': '10.20.2.10',
        'status': Device.Status.OFFLINE,
        'location': 'Bengaluru',
    },
    {
        'device_id': 'NP-SRV-013',
        'device_name': 'Hyderabad Backup Server',
        'device_type': Device.DeviceType.SERVER,
        'ip_address': '10.20.3.10',
        'status': Device.Status.ONLINE,
        'location': 'Hyderabad',
    },
    {
        'device_id': 'NP-SRV-014',
        'device_name': 'Coimbatore Authentication Server',
        'device_type': Device.DeviceType.SERVER,
        'ip_address': '10.20.4.10',
        'status': Device.Status.ONLINE,
        'location': 'Coimbatore',
    },
    {
        'device_id': 'NP-SRV-015',
        'device_name': 'Mumbai Central Syslog Server',
        'device_type': Device.DeviceType.SERVER,
        'ip_address': '10.20.5.10',
        'status': Device.Status.OFFLINE,
        'location': 'Mumbai',
    },
)


class Command(BaseCommand):
    help = 'Add the predefined NetPulse devices without changing existing records.'

    def handle(self, *args, **options):
        created_count = 0
        existing_count = 0

        for device_data in SEED_DEVICES:
            _, created = Device.objects.get_or_create(
                device_id=device_data['device_id'],
                defaults={
                    key: value
                    for key, value in device_data.items()
                    if key != 'device_id'
                },
            )
            if created:
                created_count += 1
            else:
                existing_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Created: {created_count}; '
                f'Existing: {existing_count}; '
                f'Current total: {Device.objects.count()}'
            )
        )
