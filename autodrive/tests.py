from datetime import timedelta
from io import BytesIO
from tempfile import TemporaryDirectory
from PIL import Image
from django.utils import timezone
from django.test import TestCase, override_settings
from django.urls import reverse
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from .models import Car, UserProfile, Enquiry, SavedCar


class AutoDriveTests(TestCase):
    def setUp(self):
        self.car = Car.objects.create(
            name="Creta",
            brand="Hyundai",
            year=2024,
            price=1700000,
            category="SUV",
            fuel="Petrol",
            transmission="Automatic",
            mileage="17 km/l",
            image_path="cars/creta.jpg",
            is_available=True,
        )

    def test_home_and_catalog_render(self):
        self.assertEqual(self.client.get(reverse("index")).status_code, 200)
        response = self.client.get(reverse("cars"), {"category": "SUV"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Hyundai Creta")

    def test_detail_page(self):
        response = self.client.get(reverse("car_detail", args=[self.car.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Hyundai")

    def test_compare_session(self):
        response = self.client.post(reverse("compare_add", args=[self.car.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.client.get(reverse("compare")).status_code, 200)

    def test_customer_can_save_car(self):
        user = User.objects.create_user(username="customer", password="TestPass123!")
        UserProfile.objects.create(user=user, role="CUSTOMER")
        self.client.login(username="customer", password="TestPass123!")
        self.client.post(
            reverse("toggle_saved_car", args=[self.car.pk]),
            {"next": reverse("wishlist")},
        )
        self.assertEqual(SavedCar.objects.filter(user=user, car=self.car).count(), 1)

    def test_enquiry_is_persisted(self):
        response = self.client.post(
            reverse("contact"),
            {
                "full_name": "Test Customer",
                "email": "test@example.com",
                "phone": "9876543210",
                "car": str(self.car.pk),
                "enquiry_type": "TEST_DRIVE",
                "preferred_date": timezone.localdate().isoformat(),
                "preferred_time": "11:30",
                "message": "Please call me.",
            },
        )
        self.assertRedirects(response, reverse("enquiry_success"))
        self.assertEqual(Enquiry.objects.count(), 1)

    def test_customer_cannot_access_staff_inventory(self):
        user = User.objects.create_user(username="customer2", password="TestPass123!")
        UserProfile.objects.create(user=user, role="CUSTOMER")
        self.client.login(username="customer2", password="TestPass123!")
        response = self.client.get(reverse("car_list"))
        self.assertEqual(response.status_code, 403)

    def test_staff_can_access_dashboard_and_inventory(self):
        staff = User.objects.create_user(username="salesstaff", password="TestPass123!")
        UserProfile.objects.create(user=staff, role="STAFF")
        self.client.login(username="salesstaff", password="TestPass123!")
        self.assertEqual(self.client.get(reverse("dashboard")).status_code, 200)
        self.assertEqual(self.client.get(reverse("car_list")).status_code, 200)
        self.assertEqual(self.client.get(reverse("car_create")).status_code, 200)

    def test_superuser_login_redirects_to_inventory_dashboard(self):
        User.objects.create_superuser(
            username="Super123",
            email="super@example.com",
            password="TestPassword123!",
        )
        response = self.client.post(
            reverse("login"),
            {"username": "Super123", "password": "TestPassword123!"},
        )
        self.assertRedirects(response, reverse("dashboard"))

    def test_staff_can_mark_vehicle_sold_and_available(self):
        staff = User.objects.create_user(username="inventory_staff", is_staff=True)
        self.client.force_login(staff)
        response = self.client.post(
            reverse("car_toggle_availability", args=[self.car.pk])
        )
        self.assertRedirects(response, reverse("car_list"))
        self.car.refresh_from_db()
        self.assertFalse(self.car.is_available)
        self.assertContains(self.client.get(reverse("car_list")), "Sold")

        self.client.post(reverse("car_toggle_availability", args=[self.car.pk]))
        self.car.refresh_from_db()
        self.assertTrue(self.car.is_available)

    def test_staff_can_upload_vehicle_photo(self):
        staff = User.objects.create_user(username="photo_staff", is_staff=True)
        self.client.force_login(staff)
        photo_data = BytesIO()
        Image.new("RGB", (4, 4), color="blue").save(photo_data, format="PNG")
        photo_data.seek(0)

        with TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                response = self.client.post(
                    reverse("car_create"),
                    {
                        "name": "Photo Test",
                        "brand": "AutoDrive",
                        "year": 2025,
                        "price": "2500000",
                        "category": "Sedan",
                        "seats": 5,
                        "photo": SimpleUploadedFile(
                            "photo-test.png", photo_data.read(), content_type="image/png"
                        ),
                        "is_available": "on",
                    },
                )
                self.assertEqual(
                    response.status_code,
                    302,
                    response.context["form"].errors.as_json()
                    if response.context and "form" in response.context
                    else response.content.decode(),
                )
                self.assertEqual(response.url, reverse("car_list"))
                uploaded_car = Car.objects.get(name="Photo Test")
                self.assertTrue(uploaded_car.photo.name.startswith("cars/"))
                self.assertTrue(uploaded_car.photo.storage.exists(uploaded_car.photo.name))

    def test_staff_can_update_enquiry_status(self):
        staff = User.objects.create_user(
            username="salesstaff2", password="TestPass123!"
        )
        UserProfile.objects.create(user=staff, role="STAFF")
        enquiry = Enquiry.objects.create(
            full_name="Lead Customer",
            email="lead@example.com",
            phone="9876543210",
            car=self.car,
            enquiry_type="TEST_DRIVE",
        )
        self.client.login(username="salesstaff2", password="TestPass123!")
        response = self.client.post(
            reverse("enquiry_update", args=[enquiry.pk]), {"status": "CONTACTED"}
        )
        self.assertEqual(response.status_code, 302)
        enquiry.refresh_from_db()
        self.assertEqual(enquiry.status, "CONTACTED")

    def test_catalog_contains_finance_estimator(self):
        response = self.client.get(reverse("cars"))
        self.assertContains(response, "emi-calculate")

    def test_catalog_title_contains_no_markup(self):
        response = self.client.get(reverse("cars"))
        title = response.content.decode().split("<title>")[1].split("</title>")[0]
        self.assertNotIn("<", title)
        self.assertEqual(response.content.decode().count('id="emi-calculate"'), 1)

    def test_invalid_price_filters_do_not_crash(self):
        for value in ("NaN", "Infinity", "1e9999", "invalid", "-1"):
            with self.subTest(value=value):
                response = self.client.get(
                    reverse("cars"), {"min_price": value, "max_price": value}
                )
                self.assertEqual(response.status_code, 200)

    def test_price_filter_applies(self):
        response = self.client.get(reverse("cars"), {"max_price": "1000000"})
        self.assertNotIn(self.car, response.context["cars"])

    def test_django_staff_without_profile_can_manage_inventory(self):
        user = User.objects.create_user(username="django_staff", is_staff=True)
        self.client.force_login(user)
        self.assertEqual(self.client.get(reverse("dashboard")).status_code, 200)

    def test_customer_navigation_has_no_staff_link(self):
        user = User.objects.create_user(username="ordinary_customer")
        self.client.force_login(user)
        response = self.client.get(reverse("index"))
        self.assertNotContains(response, 'href="/staff/"')

    def test_login_shows_invalid_credentials(self):
        response = self.client.post(
            reverse("login"), {"username": "unknown", "password": "incorrect"}
        )
        self.assertContains(response, "Please enter a correct username and password")

    def test_enquiry_selection_is_preserved_after_error(self):
        response = self.client.post(
            reverse("contact") + "?car=999",
            {
                "car": self.car.pk,
                "full_name": "Customer",
                "phone": "123",
                "email": "customer@example.com",
                "enquiry_type": "PRICE",
            },
        )
        self.assertEqual(response.context["form"]["car"].value(), str(self.car.pk))
        self.assertTrue(response.context["form"].errors)
        self.assertEqual(Enquiry.objects.count(), 0)

    def test_test_drive_prefills_vehicle_and_type(self):
        response = self.client.get(reverse("contact"), {"car": self.car.pk})
        self.assertEqual(response.context["form"].initial["car"], str(self.car.pk))
        self.assertEqual(response.context["form"].initial["enquiry_type"], "TEST_DRIVE")

    def test_past_date_is_rejected(self):
        response = self.client.post(
            reverse("contact"),
            {
                "full_name": "Customer",
                "email": "customer@example.com",
                "phone": "9876543210",
                "enquiry_type": "TEST_DRIVE",
                "preferred_date": (
                    timezone.localdate() - timedelta(days=1)
                ).isoformat(),
            },
        )
        self.assertContains(response, "Choose today or a future date.")
        self.assertEqual(Enquiry.objects.count(), 0)

    def test_visits_are_counted_once(self):
        self.client.get(reverse("index"))
        self.assertEqual(self.client.session["page_visits"], 1)
        self.client.get(reverse("cars"))
        self.assertEqual(self.client.session["page_visits"], 2)

    def test_vehicle_photo_urls_have_no_whitespace(self):
        for route in (
            reverse("index"),
            reverse("cars"),
            reverse("car_detail", args=[self.car.pk]),
        ):
            with self.subTest(route=route):
                self.assertContains(
                    self.client.get(route), 'src="/static/images/cars/creta.jpg"'
                )
