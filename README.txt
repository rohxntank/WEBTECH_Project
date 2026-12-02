AUTODRIVE MOTORS — MARKETVERSE-INSPIRED DEALERSHIP PROJECT
=========================================================

This is the AutoDrive Motors Django project redesigned with an editorial,
premium marketplace-style experience. It is a dealership catalogue, not a
generic shopping-cart storefront.

WHAT IS INCLUDED
----------------
CUSTOMER EXPERIENCE
- Responsive premium homepage and vehicle discovery catalogue.
- Search by make/model, category, brand, fuel and transmission filters.
- Price range filtering and sorting by price, year, featured and recently added.
- Vehicle detail pages with image, price, description and specification panel.
- Saved vehicles (login required).
- Compare up to three vehicles side by side (session-based).
- Test-drive, price, finance, exchange and general enquiries stored in SQLite.
- Vehicle finance / EMI estimator with editable price, down payment, rate and tenure.
- Customer signup, login and logout using Django authentication.

STAFF / ADMIN EXPERIENCE
- Staff dashboard with inventory and enquiry metrics.
- Inventory CRUD: create, read, update and delete vehicles, including photo uploads.
- Set vehicle availability to available or sold from the inventory list or edit form.
- Customer enquiry management with status workflow: New, Contacted, Scheduled, Closed.
- Django Admin support for cars, profiles, saved cars and enquiries.
- Customer accounts cannot access staff inventory or enquiry management.
- Staff role must be assigned by an administrator; public signup always creates Customer.

DATA AND ASSETS
- Existing SQLite database and supplied vehicle photos are retained.
- Local automotive photography replaces the hero and editorial placeholder drawings.
- Image sources are documented in autodrive/static/images/README.txt.
- Added vehicle metadata: fuel, transmission, mileage/range, seats, featured and availability.
- Added SavedCar and Enquiry database tables.
- `seed_autos` command adds/updates six sample vehicles and maps the supplied car images.

RUN ON WINDOWS
----------------
Open PowerShell in the folder that contains manage.py:

  py -m venv venv
  .\venv\Scripts\Activate.ps1
  python -m pip install -r requirements.txt
  python manage.py migrate
  python manage.py seed_autos
  python manage.py runserver

Open: http://127.0.0.1:8000/

If PowerShell blocks activation, run:
  Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass

CREATE AN ADMIN
---------------
  python manage.py createsuperuser

Open http://127.0.0.1:8000/admin/ and sign in.
To promote a user to Staff:
  Admin → User Profiles → select the user → set Role to Staff.
A superuser automatically has staff access.

STAFF ROUTES
------------
/staff/                 Dashboard
/staff/inventory/import/ Bulk inventory upload (Excel)
/inventory/             Inventory list and CRUD
/inventory/add/         Add vehicle
/staff/enquiries/       Enquiry management

The local superuser signs in at `/login/`; staff accounts open the dashboard
after signing in. Uploaded vehicle photos are saved under `media/cars/`.

BULK INVENTORY UPLOAD
---------------------
From Staff Dashboard, choose Bulk Excel upload. Download the workbook,
remove the highlighted example row from the matching vehicle category sheet,
and upload the edited `.xlsx` file (up to 5 MB). `productId` is the database
Car ID: blank creates a vehicle, while a valid ID in the same category updates
it. Blank optional fields are left unchanged during updates and use model
defaults on creates. `imageUrl` must be a complete HTTP(S) URL; `imagePath`
is a path below `static/images`.

Run the full Django suite, including bulk import coverage, with:

  python manage.py test

CUSTOMER ROUTES
---------------
/cars/                  Vehicle catalogue
/cars/<id>/             Vehicle detail
/saved/                 Saved cars
/compare/               Compare up to three cars
/contact/               Test-drive and sales enquiry form

IMPORTANT
---------
- This is a local academic/demo project. DEBUG is enabled and the SECRET_KEY
  is for local development only. Do not deploy it publicly without changing
  the secret key, disabling DEBUG, configuring ALLOWED_HOSTS and enabling
  secure HTTPS cookies.
- Prices and sample vehicle specifications are illustrative demo content.
  Confirm real inventory, on-road prices and specifications before public use.
- No payment gateway is included because vehicle purchase and finance are
  handled as dealership enquiries, not instant online checkout.

RUN ON MACOS / LINUX
--------------------
  python3 -m venv venv
  source venv/bin/activate
  python -m pip install -r requirements.txt
  python manage.py migrate
  python manage.py seed_autos
  python manage.py runserver

CHECK THE PROJECT
-----------------
  python manage.py check
  python manage.py test
  node scripts/test_frontend.cjs

Optional development formatting tools:
  python -m pip install black djlint
  black autodrive autodrive_project manage.py
  djlint autodrive/templates --reformat

Formatting settings are in pyproject.toml. Existing customer and inventory
records are retained. Run seed_autos only to add/update the sample catalogue.
