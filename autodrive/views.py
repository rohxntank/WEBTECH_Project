from decimal import Decimal, InvalidOperation
import csv
import io
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation
from django.http import HttpResponse
from django.db import transaction
from django.core.validators import URLValidator
from django.core.exceptions import ValidationError
from django.utils.text import slugify
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from functools import wraps
from django.contrib.auth.forms import AuthenticationForm
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST
from .forms import SignUpForm, CarForm, EnquiryForm
from .models import Car, UserProfile, SavedCar, Enquiry


def is_inventory_manager(user):
    if not user.is_authenticated:
        return False
    if user.is_superuser or user.is_staff:
        return True
    try:
        return user.profile.role == "STAFF"
    except UserProfile.DoesNotExist:
        return False


def staff_required(view_func):
    @login_required
    @wraps(view_func)
    def wrapped(request, *args, **kwargs):
        if not is_inventory_manager(request.user):
            raise PermissionDenied
        return view_func(request, *args, **kwargs)

    return wrapped


def home(request):
    featured = Car.objects.filter(is_available=True, featured=True)[:4]
    if not featured:
        featured = Car.objects.filter(is_available=True)[:4]
    latest = Car.objects.filter(is_available=True).order_by("-created_at")[:4]
    return render(
        request,
        "index.html",
        {
            "featured_cars": featured,
            "latest_cars": latest,
            "total_cars": Car.objects.filter(is_available=True).count(),
            "brands": Car.objects.filter(is_available=True)
            .values_list("brand", flat=True)
            .distinct(),
        },
    )


def cars(request):
    queryset = Car.objects.filter(is_available=True)
    q = request.GET.get("q", "").strip()
    category = request.GET.get("category", "").strip()
    brand = request.GET.get("brand", "").strip()
    fuel = request.GET.get("fuel", "").strip()
    transmission = request.GET.get("transmission", "").strip()
    sort = request.GET.get("sort", "featured")
    min_price = request.GET.get("min_price", "").strip()
    max_price = request.GET.get("max_price", "").strip()
    if q:
        queryset = queryset.filter(
            Q(name__icontains=q) | Q(brand__icontains=q) | Q(description__icontains=q)
        )
    if category:
        queryset = queryset.filter(category=category)
    if brand:
        queryset = queryset.filter(brand__iexact=brand)
    if fuel:
        queryset = queryset.filter(fuel=fuel)
    if transmission:
        queryset = queryset.filter(transmission=transmission)
    for raw_price, lookup in ((min_price, "price__gte"), (max_price, "price__lte")):
        if raw_price:
            try:
                price = Decimal(raw_price)
                if price.is_finite() and 0 <= price <= Decimal("9999999999.99"):
                    queryset = queryset.filter(**{lookup: price})
            except InvalidOperation:
                pass
    sort_map = {
        "price_low": "price",
        "price_high": "-price",
        "newest": "-created_at",
        "year": "-year",
        "featured": "-featured",
    }
    queryset = queryset.order_by(sort_map.get(sort, "-featured"), "-created_at")
    return render(
        request,
        "cars.html",
        {
            "cars": queryset,
            "result_count": queryset.count(),
            "categories": Car.CATEGORY_CHOICES,
            "brands": Car.objects.values_list("brand", flat=True)
            .distinct()
            .order_by("brand"),
            "fuels": Car.FUEL_CHOICES,
            "transmissions": Car.TRANSMISSION_CHOICES,
            "selected": request.GET,
            "calculator_cars": Car.objects.filter(is_available=True),
        },
    )


def car_detail(request, pk):
    car = get_object_or_404(Car, pk=pk, is_available=True)
    related = Car.objects.filter(is_available=True, category=car.category).exclude(
        pk=car.pk
    )[:3]
    is_saved = (
        request.user.is_authenticated
        and SavedCar.objects.filter(user=request.user, car=car).exists()
    )
    return render(
        request,
        "car_detail.html",
        {"car": car, "related_cars": related, "is_saved": is_saved},
    )


@login_required
@require_POST
def toggle_saved_car(request, pk):
    car = get_object_or_404(Car, pk=pk)
    saved, created = SavedCar.objects.get_or_create(user=request.user, car=car)
    if not created:
        saved.delete()
        messages.info(request, "Vehicle removed from your saved list.")
    else:
        messages.success(request, "Vehicle saved to your shortlist.")
    next_url = request.POST.get("next", "")
    if next_url and url_has_allowed_host_and_scheme(
        next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        return redirect(next_url)
    return redirect("wishlist")


@login_required
def wishlist(request):
    saved_cars = SavedCar.objects.filter(user=request.user).select_related("car")
    return render(request, "wishlist.html", {"saved_cars": saved_cars})


@require_POST
def compare_add(request, pk):
    get_object_or_404(Car, pk=pk, is_available=True)
    ids = request.session.get("compare_cars", [])
    if str(pk) not in [str(x) for x in ids]:
        if len(ids) >= 3:
            messages.warning(request, "Compare up to three vehicles at a time.")
        else:
            ids.append(pk)
            request.session["compare_cars"] = ids
            messages.success(request, "Vehicle added to comparison.")
    next_url = request.POST.get("next", "")
    if next_url and url_has_allowed_host_and_scheme(
        next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        return redirect(next_url)
    return redirect("compare")


@require_POST
def compare_remove(request, pk):
    request.session["compare_cars"] = [
        x for x in request.session.get("compare_cars", []) if str(x) != str(pk)
    ]
    return redirect("compare")


def compare(request):
    ids = request.session.get("compare_cars", [])
    compare_cars = list(Car.objects.filter(pk__in=ids, is_available=True))
    compare_cars.sort(key=lambda car: ids.index(car.pk) if car.pk in ids else 99)
    return render(request, "compare.html", {"compare_cars": compare_cars})


def contact(request):
    form = EnquiryForm(
        request.POST if request.method == "POST" else None,
        initial={
            "car": request.GET.get("car"),
            "enquiry_type": request.GET.get("type", "TEST_DRIVE"),
        },
    )
    if request.method == "POST" and form.is_valid():
        enquiry = form.save(commit=False)
        if request.user.is_authenticated:
            enquiry.customer = request.user
            if not enquiry.full_name:
                enquiry.full_name = (
                    request.user.get_full_name() or request.user.username
                )
            if not enquiry.email:
                enquiry.email = request.user.email
        enquiry.save()
        messages.success(
            request, "Your enquiry is with our team. We’ll be in touch shortly."
        )
        return redirect("enquiry_success")
    return render(request, "contact.html", {"form": form})


def enquiry_success(request):
    return render(request, "success.html")


def signup(request):
    if request.user.is_authenticated:
        return redirect("index")
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        UserProfile.objects.create(user=user, role="CUSTOMER")
        login(request, user)
        request.session.set_expiry(1800)
        request.session["session_username"] = user.username
        request.session["session_role"] = "CUSTOMER"
        messages.success(request, "Your AutoDrive account is ready.")
        return redirect("index")
    return render(
        request,
        "auth.html",
        {"form": form, "page_title": "Create your account", "auth_mode": "signup"},
    )


def user_login(request):
    if request.user.is_authenticated:
        return redirect(
            "dashboard" if is_inventory_manager(request.user) else "index"
        )
    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.get_user()
        login(request, user)
        request.session.set_expiry(1800)
        request.session["session_username"] = user.username
        request.session["session_role"] = (
            "ADMIN"
            if user.is_superuser
            else getattr(getattr(user, "profile", None), "role", "CUSTOMER")
        )
        messages.success(request, "Welcome back.")
        next_url = request.POST.get("next") or request.GET.get("next")
        if next_url and url_has_allowed_host_and_scheme(
            next_url,
            allowed_hosts={request.get_host()},
            require_https=request.is_secure(),
        ):
            return redirect(next_url)
        return redirect("dashboard" if is_inventory_manager(user) else "index")
    return render(
        request,
        "auth.html",
        {
            "form": form,
            "page_title": "Welcome back",
            "auth_mode": "login",
            "next": request.GET.get("next", ""),
        },
    )


@require_POST
def user_logout(request):
    logout(request)
    messages.info(request, "You have been signed out.")
    return redirect("index")


@staff_required
def dashboard(request):
    return render(
        request,
        "dashboard.html",
        {
            "total_cars": Car.objects.count(),
            "available_cars": Car.objects.filter(is_available=True).count(),
            "total_enquiries": Enquiry.objects.count(),
            "new_enquiries": Enquiry.objects.filter(status="NEW").count(),
            "latest_enquiries": Enquiry.objects.select_related("car").all()[:8],
            "inventory": Car.objects.all()[:6],
        },
    )


CAR_IMPORT_HEADERS = ["productId", "name", "brand", "year", "price", "category", "description", "imageUrl", "imagePath", "mileage", "fuel", "transmission", "seats", "featured", "active"]


@staff_required
def car_import_template(request):
    workbook = Workbook()
    instructions = workbook.active
    instructions.title = "Instructions"
    lines = [
        ["AutoDrive Motors — Inventory Upload"],
        ["Required fields: name, brand, year, price, category."],
        ["Use the matching category worksheet. Remove the clearly marked EXAMPLE row before uploading."],
        ["productId is the Car database ID (a positive integer). Blank creates a new vehicle; an existing ID updates it."],
        ["Optional blanks use model defaults on create. On update, blank optional fields are left unchanged."],
        ["imageUrl must be a complete http:// or https:// URL. imagePath is a path under static/images, e.g. cars/creta.jpg."],
        ["featured and active accept TRUE/FALSE. active maps to vehicle availability."],
        ["Price must be nonnegative; year 1900–2100; seats a positive whole number."],
    ]
    for line in lines: instructions.append(line)
    examples = {"Sedan": ("BMW", 2024, 4500000, "Example premium sedan"), "SUV": ("Hyundai", 2025, 1800000, "Example family SUV"), "Hatchback": ("Maruti", 2025, 800000, "Example city hatchback"), "Electric": ("Tata", 2025, 1500000, "Example electric vehicle"), "Luxury": ("Mercedes-Benz", 2025, 8500000, "Example luxury vehicle")}
    for category, _label in Car.CATEGORY_CHOICES:
        brand, year, price, description = examples.get(category, ("AutoDrive", 2025, 1000000, "Example vehicle"))
        example = ["", "EXAMPLE — remove before upload", brand, year, price, category, description, "", "", "", "", "", 5, False, True]
        sheet = workbook.create_sheet(category)
        sheet.append(CAR_IMPORT_HEADERS)
        sheet.append(example)
        sheet.freeze_panes = "A2"
        for cell in sheet[1]: cell.font = Font(bold=True, color="FFFFFF"); cell.fill = PatternFill("solid", fgColor="263238")
        for cell in sheet[2]: cell.fill = PatternFill("solid", fgColor="FFF2CC")
        for idx, header in enumerate(CAR_IMPORT_HEADERS, 1): sheet.column_dimensions[sheet.cell(1, idx).column_letter].width = min(max(len(header) + 3, 14), 38)
        sheet.auto_filter.ref = f"A1:O2"
        sheet.add_data_validation(DataValidation(type="list", formula1='"TRUE,FALSE"', allow_blank=True))
        sheet.data_validations.dataValidation[0].add("N2:O1000")
        category_validation = DataValidation(type="list", formula1='"Sedan,SUV,Hatchback,Electric,Luxury"', allow_blank=True)
        sheet.add_data_validation(category_validation)
        category_validation.add("F2:F1000")
        sheet["E2"].number_format = '₹#,##0.00'
    response = HttpResponse(content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    response["Content-Disposition"] = 'attachment; filename="AutoDrive_Inventory_Template.xlsx"'
    workbook.save(response)
    return response


@staff_required
def car_import(request):
    result = None
    errors = []
    if request.method == "POST":
        upload = request.FILES.get("workbook")
        category = request.POST.get("category", "")
        if not upload or not upload.name.lower().endswith(".xlsx"):
            errors.append({"row": "—", "column": "File", "message": "Choose an .xlsx workbook."})
        elif upload.size > 5 * 1024 * 1024:
            errors.append({"row": "—", "column": "File", "message": "Workbook must be 5 MB or smaller."})
        elif category not in dict(Car.CATEGORY_CHOICES):
            errors.append({"row": "—", "column": "Category", "message": "Choose a valid inventory category."})
        else:
            try:
                book = load_workbook(upload, data_only=False, read_only=False)
                if category not in book.sheetnames:
                    errors.append({"row": "—", "column": "Worksheet", "message": f"Missing worksheet named {category}."})
                else:
                    sheet = book[category]
                    headers = [cell.value for cell in sheet[1]]
                    if headers != CAR_IMPORT_HEADERS:
                        errors.append({"row": 1, "column": "Headers", "message": "Headers must exactly match the downloaded template."})
                    else:
                        result = {"processed": 0, "created": 0, "updated": 0, "failed": 0}
                        rows = list(sheet.iter_rows(min_row=2, values_only=False))
                        ids = {}
                        for rownum, cells in enumerate(rows, 2):
                            vals = {CAR_IMPORT_HEADERS[i]: cells[i].value if i < len(cells) else None for i in range(len(CAR_IMPORT_HEADERS))}
                            if not any(v is not None for v in vals.values()): continue
                            error_count = len(errors)
                            for col, cell in zip(CAR_IMPORT_HEADERS, cells):
                                if cell.data_type == "f": errors.append({"row": rownum, "column": col, "message": "Formulas are not allowed; enter a value."})
                            pid = vals["productId"]
                            if pid not in (None, ""):
                                try: pid = int(pid)
                                except (ValueError, TypeError): errors.append({"row": rownum, "column": "productId", "message": "Must be a positive integer ID."}); continue
                                if pid in ids: errors.append({"row": rownum, "column": "productId", "message": f"Duplicate ID also appears on row {ids[pid]}."}); continue
                                ids[pid] = rownum
                            name, brand, year, price = vals["name"], vals["brand"], vals["year"], vals["price"]
                            if str(name or "").strip().upper().startswith("EXAMPLE"):
                                errors.append({"row": rownum, "column": "name", "message": "Remove the highlighted example row before uploading."})
                            if vals["category"] != category:
                                errors.append({"row": rownum, "column": "category", "message": f"This worksheet only accepts {category} vehicles."})
                            for field, value in (("name", name), ("brand", brand), ("year", year), ("price", price)):
                                if value in (None, ""): errors.append({"row": rownum, "column": field, "message": "This field is required."})
                            try:
                                year = int(year); price = Decimal(str(price))
                                if not 1900 <= year <= 2100: raise ValueError()
                                if price < 0: raise ValueError()
                            except (ValueError, TypeError, InvalidOperation): errors.append({"row": rownum, "column": "year/price", "message": "Enter year 1900–2100 and a nonnegative price."}); continue
                            for field, limit in (("name",100),("brand",60),("mileage",40),("imagePath",180)):
                                if vals[field] and len(str(vals[field])) > limit: errors.append({"row": rownum, "column": field, "message": f"Maximum length is {limit} characters."})
                            if vals["imageUrl"] and len(str(vals["imageUrl"])) > 200: errors.append({"row": rownum, "column": "imageUrl", "message": "Maximum length is 200 characters."})
                            if vals["fuel"] and vals["fuel"] not in dict(Car.FUEL_CHOICES): errors.append({"row": rownum, "column": "fuel", "message": "Choose a fuel type listed in the template."})
                            if vals["transmission"] and vals["transmission"] not in dict(Car.TRANSMISSION_CHOICES): errors.append({"row": rownum, "column": "transmission", "message": "Choose a transmission listed in the template."})
                            if vals["imageUrl"]:
                                try: URLValidator()(str(vals["imageUrl"]))
                                except ValidationError: errors.append({"row": rownum, "column": "imageUrl", "message": "Enter a complete valid image URL."})
                                if not str(vals["imageUrl"]).lower().startswith(("http://", "https://")): errors.append({"row": rownum, "column": "imageUrl", "message": "Image URL must start with http:// or https://."})
                            for flag in ("featured", "active"):
                                if vals[flag] not in (None, "", True, False, 0, 1, "TRUE", "FALSE", "true", "false", "YES", "NO"):
                                    errors.append({"row": rownum, "column": flag, "message": "Use TRUE or FALSE."})
                            try:
                                if vals["seats"] not in (None, "") and int(vals["seats"]) < 1: raise ValueError()
                            except (ValueError, TypeError): errors.append({"row": rownum, "column": "seats", "message": "Enter a positive whole number."})
                            if len(errors) > error_count: continue
                            try:
                                with transaction.atomic():
                                    car = None
                                    if pid:
                                        car = Car.objects.filter(pk=pid).first()
                                        if car and car.category != category: raise ValueError("This ID belongs to a different category.")
                                    created = car is None
                                    if created: car = Car(category=category)
                                    mapping = {"name":"name", "brand":"brand", "year":"year", "price":"price", "description":"description", "image_url":"imageUrl", "image_path":"imagePath", "mileage":"mileage", "fuel":"fuel", "transmission":"transmission", "seats":"seats"}
                                    for model_field, source in mapping.items():
                                        value = vals[source]
                                        if value not in (None, ""): setattr(car, model_field, value)
                                        elif created and model_field in ("description", "image_url", "image_path", "mileage", "fuel", "transmission"): setattr(car, model_field, "")
                                    car.featured = str(vals["featured"]).lower() in ("true", "1", "yes") if vals["featured"] not in (None, "") else (False if created else car.featured)
                                    car.is_available = str(vals["active"]).lower() in ("true", "1", "yes") if vals["active"] not in (None, "") else (True if created else car.is_available)
                                    car.save()
                                    result["created" if created else "updated"] += 1
                            except Exception as exc:
                                errors.append({"row": rownum, "column": "productId", "message": str(exc) or "Could not save this row."})
                        result["failed"] = len({e["row"] for e in errors if isinstance(e["row"], int)})
                        result["processed"] = result["created"] + result["updated"] + result["failed"]
                        request.session["car_import_errors"] = errors
            except Exception:
                errors.append({"row": "—", "column": "Workbook", "message": "Could not read this .xlsx workbook. Download a fresh template and try again."})
        if result is None: result = {"processed": 0, "created": 0, "updated": 0, "failed": 0}
    return render(request, "car_import.html", {"result": result, "errors": errors, "categories": Car.CATEGORY_CHOICES})


@staff_required
def car_import_error_report(request):
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="AutoDrive_Import_Errors.csv"'
    writer = csv.writer(response); writer.writerow(["Excel row", "Column", "Error"])
    for error in request.session.get("car_import_errors", []): writer.writerow([error.get("row"), error.get("column"), error.get("message")])
    return response


@staff_required
def car_list(request):
    q = request.GET.get("q", "").strip()
    inventory = Car.objects.all()
    if q:
        inventory = inventory.filter(Q(name__icontains=q) | Q(brand__icontains=q))
    return render(request, "car_list.html", {"cars": inventory, "q": q})


@staff_required
def car_create(request):
    form = CarForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Vehicle added to inventory.")
        return redirect("car_list")
    return render(
        request, "car_form.html", {"form": form, "page_title": "Add a vehicle"}
    )


@staff_required
def car_update(request, pk):
    car = get_object_or_404(Car, pk=pk)
    form = CarForm(request.POST or None, request.FILES or None, instance=car)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Vehicle details updated.")
        return redirect("car_list")
    return render(
        request,
        "car_form.html",
        {"form": form, "page_title": "Edit vehicle", "car": car},
    )


@staff_required
@require_POST
def car_delete(request, pk):
    car = get_object_or_404(Car, pk=pk)
    car.delete()
    messages.success(request, "Vehicle deleted from inventory.")
    return redirect("car_list")


@staff_required
@require_POST
def car_toggle_availability(request, pk):
    car = get_object_or_404(Car, pk=pk)
    car.is_available = not car.is_available
    car.save(update_fields=["is_available"])
    status = "available" if car.is_available else "sold"
    messages.success(request, f"{car.display_name} marked as {status}.")
    return redirect("car_list")


@staff_required
def enquiry_list(request):
    enquiries = Enquiry.objects.select_related("car", "customer").all()
    status = request.GET.get("status", "")
    if status:
        enquiries = enquiries.filter(status=status)
    return render(
        request,
        "enquiry_list.html",
        {
            "enquiries": enquiries,
            "selected_status": status,
            "statuses": Enquiry.STATUS_CHOICES,
        },
    )


@staff_required
@require_POST
def enquiry_update(request, pk):
    enquiry = get_object_or_404(Enquiry, pk=pk)
    status = request.POST.get("status")
    if status in dict(Enquiry.STATUS_CHOICES):
        enquiry.status = status
        enquiry.save(update_fields=["status"])
        messages.success(request, "Enquiry status updated.")
    return redirect("enquiry_list")
