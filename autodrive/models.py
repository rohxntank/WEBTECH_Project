from django.db import models
from django.contrib.auth.models import User


class Car(models.Model):
    CATEGORY_CHOICES = [
        ("Sedan", "Sedan"),
        ("SUV", "SUV"),
        ("Hatchback", "Hatchback"),
        ("Electric", "Electric"),
        ("Luxury", "Luxury"),
    ]
    FUEL_CHOICES = [
        ("Petrol", "Petrol"),
        ("Diesel", "Diesel"),
        ("CNG", "CNG"),
        ("Electric", "Electric"),
        ("Hybrid", "Hybrid"),
    ]
    TRANSMISSION_CHOICES = [("Automatic", "Automatic"), ("Manual", "Manual")]

    name = models.CharField(max_length=100)
    brand = models.CharField(max_length=60)
    year = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=12, decimal_places=2)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    description = models.TextField(blank=True)
    photo = models.ImageField(upload_to="cars/", blank=True)
    image_url = models.URLField(blank=True)
    image_path = models.CharField(
        max_length=180,
        blank=True,
        help_text="Path inside static/images, e.g. cars/creta.jpg",
    )
    mileage = models.CharField(
        max_length=40, blank=True, help_text="For example: 17.4 km/l or 450 km range"
    )
    fuel = models.CharField(max_length=20, choices=FUEL_CHOICES, blank=True)
    transmission = models.CharField(
        max_length=20, choices=TRANSMISSION_CHOICES, blank=True
    )
    seats = models.PositiveSmallIntegerField(default=5)
    featured = models.BooleanField(default=False)
    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-featured", "-created_at"]

    def __str__(self):
        return f"{self.brand} {self.name} ({self.year})"

    @property
    def display_name(self):
        return f"{self.brand} {self.name}"


class UserProfile(models.Model):
    ROLE_CHOICES = [("CUSTOMER", "Customer"), ("STAFF", "Staff")]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default="CUSTOMER")

    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"


class SavedCar(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="saved_cars")
    car = models.ForeignKey(Car, on_delete=models.CASCADE, related_name="saved_by")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(fields=["user", "car"], name="unique_saved_car")
        ]

    def __str__(self):
        return f"{self.user.username}: {self.car}"


class Enquiry(models.Model):
    ENQUIRY_TYPES = [
        ("TEST_DRIVE", "Test drive"),
        ("PRICE", "Price enquiry"),
        ("FINANCE", "Finance"),
        ("EXCHANGE", "Vehicle exchange"),
        ("GENERAL", "General enquiry"),
    ]
    STATUS_CHOICES = [
        ("NEW", "New"),
        ("CONTACTED", "Contacted"),
        ("SCHEDULED", "Scheduled"),
        ("CLOSED", "Closed"),
    ]
    customer = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name="enquiries"
    )
    full_name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    car = models.ForeignKey(
        Car, on_delete=models.SET_NULL, null=True, blank=True, related_name="enquiries"
    )
    enquiry_type = models.CharField(
        max_length=20, choices=ENQUIRY_TYPES, default="GENERAL"
    )
    preferred_date = models.DateField(null=True, blank=True)
    preferred_time = models.TimeField(null=True, blank=True)
    message = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="NEW")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.full_name} - {self.get_enquiry_type_display()}"
