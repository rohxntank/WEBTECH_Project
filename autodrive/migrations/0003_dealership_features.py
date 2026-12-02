from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("autodrive", "0002_userprofile"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]
    operations = [
        migrations.AddField(
            model_name="car",
            name="image_path",
            field=models.CharField(
                blank=True,
                help_text="Path inside static/images, e.g. cars/creta.jpg",
                max_length=180,
            ),
        ),
        migrations.AddField(
            model_name="car",
            name="mileage",
            field=models.CharField(
                blank=True,
                help_text="For example: 17.4 km/l or 450 km range",
                max_length=40,
            ),
        ),
        migrations.AddField(
            model_name="car",
            name="fuel",
            field=models.CharField(
                blank=True,
                choices=[
                    ("Petrol", "Petrol"),
                    ("Diesel", "Diesel"),
                    ("CNG", "CNG"),
                    ("Electric", "Electric"),
                    ("Hybrid", "Hybrid"),
                ],
                max_length=20,
            ),
        ),
        migrations.AddField(
            model_name="car",
            name="transmission",
            field=models.CharField(
                blank=True,
                choices=[("Automatic", "Automatic"), ("Manual", "Manual")],
                max_length=20,
            ),
        ),
        migrations.AddField(
            model_name="car",
            name="seats",
            field=models.PositiveSmallIntegerField(default=5),
        ),
        migrations.AddField(
            model_name="car", name="featured", field=models.BooleanField(default=False)
        ),
        migrations.AddField(
            model_name="car",
            name="is_available",
            field=models.BooleanField(default=True),
        ),
        migrations.CreateModel(
            name="SavedCar",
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
                ("created_at", models.DateTimeField(auto_now_add=True)),
                (
                    "car",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="saved_by",
                        to="autodrive.car",
                    ),
                ),
                (
                    "user",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="saved_cars",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
            ],
            options={"ordering": ["-created_at"]},
        ),
        migrations.AddConstraint(
            model_name="savedcar",
            constraint=models.UniqueConstraint(
                fields=("user", "car"), name="unique_saved_car"
            ),
        ),
        migrations.CreateModel(
            name="Enquiry",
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
                ("full_name", models.CharField(max_length=120)),
                ("email", models.EmailField(max_length=254)),
                ("phone", models.CharField(max_length=20)),
                (
                    "enquiry_type",
                    models.CharField(
                        choices=[
                            ("TEST_DRIVE", "Test drive"),
                            ("PRICE", "Price enquiry"),
                            ("FINANCE", "Finance"),
                            ("EXCHANGE", "Vehicle exchange"),
                            ("GENERAL", "General enquiry"),
                        ],
                        default="GENERAL",
                        max_length=20,
                    ),
                ),
                ("preferred_date", models.DateField(blank=True, null=True)),
                ("preferred_time", models.TimeField(blank=True, null=True)),
                ("message", models.TextField(blank=True)),
                (
                    "status",
                    models.CharField(
                        choices=[
                            ("NEW", "New"),
                            ("CONTACTED", "Contacted"),
                            ("SCHEDULED", "Scheduled"),
                            ("CLOSED", "Closed"),
                        ],
                        default="NEW",
                        max_length=20,
                    ),
                ),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                (
                    "car",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="enquiries",
                        to="autodrive.car",
                    ),
                ),
                (
                    "customer",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="enquiries",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
            ],
            options={"ordering": ["-created_at"]},
        ),
        migrations.AlterModelOptions(
            name="car",
            options={"ordering": ["-featured", "-created_at"]},
        ),
    ]
