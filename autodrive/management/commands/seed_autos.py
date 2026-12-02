from django.core.management.base import BaseCommand
from autodrive.models import Car

VEHICLES = [
    dict(
        brand="BMW",
        name="3 Series",
        year=2024,
        price=6500000,
        category="Luxury",
        fuel="Petrol",
        transmission="Automatic",
        mileage="15.3 km/l",
        seats=5,
        image_path="cars/bmw3series.jpg",
        featured=True,
        description="A balanced luxury sports sedan with a driver-focused cabin, confident road manners and premium comfort.",
    ),
    dict(
        brand="Hyundai",
        name="Creta",
        year=2024,
        price=1700000,
        category="SUV",
        fuel="Petrol",
        transmission="Automatic",
        mileage="17.4 km/l",
        seats=5,
        image_path="cars/creta.jpg",
        featured=True,
        description="A versatile SUV with a comfortable cabin, modern technology and everyday practicality.",
    ),
    dict(
        brand="Honda",
        name="City",
        year=2024,
        price=1550000,
        category="Sedan",
        fuel="Petrol",
        transmission="Automatic",
        mileage="18.4 km/l",
        seats=5,
        image_path="cars/hcity.jpg",
        featured=True,
        description="A refined sedan known for its spacious cabin, smooth drive and dependable comfort.",
    ),
    dict(
        brand="Tata",
        name="Nexon",
        year=2024,
        price=1450000,
        category="SUV",
        fuel="Petrol",
        transmission="Automatic",
        mileage="17.0 km/l",
        seats=5,
        image_path="cars/nexon.jpg",
        featured=True,
        description="A compact SUV with a confident stance, practical features and a comfortable ride.",
    ),
    dict(
        brand="Mahindra",
        name="XUV700",
        year=2024,
        price=2650000,
        category="SUV",
        fuel="Diesel",
        transmission="Automatic",
        mileage="16.5 km/l",
        seats=7,
        image_path="cars/xuv700.jpg",
        featured=False,
        description="A spacious, feature-rich SUV designed for family journeys and long-distance comfort.",
    ),
    dict(
        brand="Tata",
        name="Punch EV",
        year=2024,
        price=1450000,
        category="Electric",
        fuel="Electric",
        transmission="Automatic",
        mileage="421 km range",
        seats=5,
        image_path="cars/punch.jpg",
        featured=False,
        description="An electric compact SUV built for city-friendly dimensions and quiet, responsive driving.",
    ),
]


class Command(BaseCommand):
    help = "Add or update the sample AutoDrive vehicle catalogue."

    def handle(self, *args, **options):
        for item in VEHICLES:
            Car.objects.update_or_create(
                brand=item["brand"], name=item["name"], defaults=item
            )
        self.stdout.write(
            self.style.SUCCESS(
                f"AutoDrive catalogue ready: {len(VEHICLES)} sample vehicles."
            )
        )
