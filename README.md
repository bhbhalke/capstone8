# NetPulse Django Backend

This is an independent Django implementation of the NetPulse network-monitoring
scenario. It uses Django's built-in admin and a local SQLite database. It does
not connect to any other NetPulse application or database.

## Server-rendered pages

The Django frontend uses views and templates with plain CSS:

- `/` — dashboard with live total, online, offline, and distinct-location counts.
- `/devices/` — inventory with server-side search and type/status filters.
- `/admin/` — Django Admin for device management.

The inventory filters submit a GET request, so filter values can be bookmarked
or shared. Search checks device name, ID, IP address, and location. The Add
Device action links to Django Admin's device creation form.

Django follows the Model-Template-View (MTV) request flow: **browser → URL
configuration → view → model/ORM → SQLite → template → browser**. The URL
configuration routes a request to a view; the view queries the model through
the ORM, SQLite supplies the data, and Django renders the selected template
into the response sent back to the browser.

## Requirements and setup

Python 3.12 or newer is recommended. From the workspace root, create a virtual
environment if one does not already exist:

```powershell
py -3.12 -m venv .venv
```

Activate it in Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell prevents activation due to its execution policy, use the policy
approved for your machine or run commands with the environment's Python
executable directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

After activation, install the project dependencies:

```powershell
python -m pip install -r requirements.txt
```

On Linux or macOS, the equivalent commands are:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Database and migrations

The project uses Django's default SQLite backend. The local `db.sqlite3` file
is created by migrations and is excluded from version control.

Run the model checks and create/apply migrations:

```powershell
python manage.py check
python manage.py makemigrations
python manage.py migrate
python manage.py makemigrations --check --dry-run
python manage.py showmigrations devices
```

The `devices` app contains the `Device` model. Its fields include a unique
device ID, name, device type (Router, Switch, or Server), IP address, status
(Online by default, or Offline), location, and creation timestamp.

## Django ORM

Start an interactive Django shell with:

```powershell
python manage.py shell
```

Then use the ORM to create, retrieve, update, and delete devices:

```python
from devices.models import Device

device = Device.objects.create(
    device_id="NP-001",
    device_name="Core Router",
    device_type=Device.DeviceType.ROUTER,
    ip_address="192.0.2.10",
    location="Main Office",
)
Device.objects.all()
Device.objects.count()
Device.objects.filter(status=Device.Status.ONLINE)
Device.objects.filter(device_type=Device.DeviceType.ROUTER)
Device.objects.filter(location="Chennai")
Device.objects.filter(device_name__icontains="server")
device.device_name = "Main Core Router"
device.save()
device.delete()
```

The ORM maps Python model/queryset operations to SQL: `Device.objects.all()`
selects rows, `.count()` performs a database count, and `.filter(...)` builds a
SQL `WHERE` condition. Field lookups such as `__icontains` become a
case-insensitive substring match in the database. Django parameterizes these
queries and converts model fields and choice values to their stored columns.

## Seed devices

Create the predefined network inventory without overwriting existing Device
records:

```powershell
python manage.py seed_devices
```

The command uses each unique device ID with `get_or_create`; repeat runs are
safe and report created, existing, and current total counts. On a fresh
database, it creates exactly 15 devices: five Routers, five Switches, and five
Servers across Chennai, Bengaluru, Hyderabad, Coimbatore, and Mumbai. The
seed set has 11 Online and 4 Offline devices, so the dashboard shows 15 total,
11 online, 4 offline, and 5 locations. If the database already contains
records, the command preserves them and the dashboard displays actual totals.

## Verification screenshots checklist

- Dashboard shows database-backed total, online, offline, and location counts.
- Inventory shows the seeded device rows with ID, name, type, IP, status,
  location, and created date.
- Search results work for device name, ID, IP address, and location.
- Type and status filters can be applied together, then cleared.
- An unmatched search displays the empty state.
- Django Admin device list search and type/status filters work after signing
  in; Add device opens the admin creation form.

## Admin site

Create an administrator interactively; Django will prompt for the username,
email address, and password. Do not put credentials in source code:

```powershell
python manage.py createsuperuser
```

Start the development server and open the admin site:

```powershell
python manage.py runserver
```

Visit <http://127.0.0.1:8000/admin/> and sign in with the superuser created
above. The Devices admin supports the default Django create, view, update, and
delete workflows, with search by device ID/name/IP and filters by type/status.
To use the locally verified development port, start the server with
`python manage.py runserver 8085` and visit
<http://127.0.0.1:8085/admin/>.

## Tests

Run the app's model and admin tests:

```powershell
python manage.py test devices
```
