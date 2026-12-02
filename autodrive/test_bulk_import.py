from io import BytesIO

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from openpyxl import Workbook, load_workbook

from autodrive.models import Car
from autodrive.views import CAR_IMPORT_HEADERS


class BulkCarImportTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_superuser("admin", "admin@example.com", "pass")
        self.client.force_login(self.user)
        self.initial_car_count = Car.objects.count()

    def workbook(self, rows, category="Sedan"):
        book = Workbook()
        sheet = book.active
        sheet.title = category
        sheet.append(CAR_IMPORT_HEADERS)
        for row in rows:
            sheet.append(row)
        output = BytesIO()
        book.save(output)
        output.seek(0)
        return output

    def row(self, **updates):
        values = {"productId": None, "name": "Roadster", "brand": "Test", "year": 2025, "price": 1000000, "category": "Sedan", "description": "Test car", "imageUrl": "", "imagePath": "", "mileage": "", "fuel": "", "transmission": "", "seats": 5, "featured": False, "active": True}
        values.update(updates)
        return [values[key] for key in CAR_IMPORT_HEADERS]

    def upload(self, content):
        return self.client.post(reverse("car_import"), {"category": "Sedan", "workbook": SimpleUploadedFile("cars.xlsx", content.getvalue(), content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")})

    def test_template_has_category_sheets_and_exact_headers(self):
        response = self.client.get(reverse("car_import_template"))
        book = load_workbook(BytesIO(response.content), read_only=True)
        self.assertEqual(book.sheetnames, ["Instructions", "Sedan", "SUV", "Hatchback", "Electric", "Luxury"])
        self.assertEqual(list(book["Sedan"].values)[0], tuple(CAR_IMPORT_HEADERS))

    def test_create_and_update(self):
        self.upload(self.workbook([self.row()]))
        car = Car.objects.get(name="Roadster")
        self.upload(self.workbook([self.row(productId=car.pk, name="Updated")]))
        car.refresh_from_db()
        self.assertEqual(car.name, "Updated")
        self.assertEqual(Car.objects.count(), self.initial_car_count + 1)

    def test_invalid_duplicate_and_category_mismatch_rows_are_rejected(self):
        car = Car.objects.create(name="Other", brand="Test", year=2024, price=1, category="SUV")
        response = self.upload(self.workbook([self.row(productId=car.pk), self.row(productId=car.pk)]))
        self.assertContains(response, "different category")
        self.assertContains(response, "Duplicate ID")
        self.assertEqual(Car.objects.count(), self.initial_car_count + 1)

    def test_invalid_price_does_not_create_and_valid_row_imports(self):
        response = self.upload(self.workbook([self.row(name="Bad", price=-1), self.row(name="Good")]))
        self.assertContains(response, "nonnegative price")
        self.assertTrue(Car.objects.filter(name="Good").exists())
        self.assertFalse(Car.objects.filter(name="Bad").exists())

    def test_formula_row_is_rejected(self):
        response = self.upload(self.workbook([self.row(name="=1+1")]))
        self.assertContains(response, "Formulas are not allowed")
        self.assertEqual(Car.objects.count(), self.initial_car_count)

    def test_invalid_url_row_rolls_back_without_partial_product(self):
        response = self.upload(self.workbook([self.row(imageUrl="not-a-url")]))
        self.assertContains(response, "valid image URL")
        self.assertEqual(Car.objects.count(), self.initial_car_count)
