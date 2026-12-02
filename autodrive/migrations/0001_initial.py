from django.db import migrations, models


def add_sample_cars(apps, schema_editor):
    Car = apps.get_model("autodrive", "Car")
    samples = [
        {
            "name": "3 Series",
            "brand": "BMW",
            "year": 2024,
            "price": "6500000.00",
            "category": "Luxury",
            "description": "Sporty premium sedan.",
        },
        {
            "name": "C-Class",
            "brand": "Mercedes-Benz",
            "year": 2023,
            "price": "6200000.00",
            "category": "Luxury",
            "description": "Comfort-focused luxury sedan.",
        },
        {
            "name": "Creta",
            "brand": "Hyundai",
            "year": 2024,
            "price": "1700000.00",
            "category": "SUV",
            "description": "Practical family SUV.",
        },
    ]
    for item in samples:
        Car.objects.get_or_create(brand=item["brand"], name=item["name"], defaults=item)


class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name="Car",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("name", models.CharField(max_length=100)),
                ("brand", models.CharField(max_length=60)),
                ("year", models.PositiveIntegerField()),
                ("price", models.DecimalField(decimal_places=2, max_digits=12)),
                (
                    "category",
                    models.CharField(
                        choices=[
                            ("Sedan", "Sedan"),
                            ("SUV", "SUV"),
                            ("Hatchback", "Hatchback"),
                            ("Electric", "Electric"),
                            ("Luxury", "Luxury"),
                        ],
                        max_length=20,
                    ),
                ),
                ("description", models.TextField(blank=True)),
                ("image_url", models.URLField(blank=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
            options={"ordering": ["-created_at"]},
        ),
        migrations.RunPython(add_sample_cars, migrations.RunPython.noop),
    ]
