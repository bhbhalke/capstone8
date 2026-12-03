from django.db.models import Q
from django.shortcuts import render
from django.urls import reverse

from .models import Device


def dashboard(request):
    devices = Device.objects.all()
    context = {
        'total_devices': devices.count(),
        'online_devices': devices.filter(status=Device.Status.ONLINE).count(),
        'offline_devices': devices.filter(status=Device.Status.OFFLINE).count(),
        'location_count': devices.values('location').distinct().count(),
    }
    return render(request, 'devices/dashboard.html', context)


def device_list(request):
    search_query = request.GET.get('q', '').strip()
    device_type = request.GET.get('device_type', '')
    status = request.GET.get('status', '')

    devices = Device.objects.all()
    if search_query:
        devices = devices.filter(
            Q(device_name__icontains=search_query)
            | Q(device_id__icontains=search_query)
            | Q(ip_address__icontains=search_query)
            | Q(location__icontains=search_query)
        )
    if device_type in Device.DeviceType.values:
        devices = devices.filter(device_type=device_type)
    if status in Device.Status.values:
        devices = devices.filter(status=status)

    context = {
        'devices': devices.order_by('device_id'),
        'search_query': search_query,
        'selected_device_type': device_type,
        'selected_status': status,
        'device_types': Device.DeviceType.choices,
        'statuses': Device.Status.choices,
        'admin_add_url': reverse('admin:devices_device_add'),
    }
    return render(request, 'devices/device_list.html', context)
