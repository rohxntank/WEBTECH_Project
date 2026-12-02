from django.contrib import admin
from .models import Car, UserProfile, SavedCar, Enquiry


@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    list_display = (
        "brand",
        "name",
        "year",
        "category",
        "price",
        "fuel",
        "is_available",
        "featured",
    )
    list_filter = ("category", "fuel", "transmission", "is_available", "featured")
    search_fields = ("brand", "name")
    list_editable = ("is_available", "featured")


@admin.register(Enquiry)
class EnquiryAdmin(admin.ModelAdmin):
    list_display = ("full_name", "car", "enquiry_type", "status", "created_at")
    list_filter = ("status", "enquiry_type", "created_at")
    search_fields = ("full_name", "email", "phone")
    list_editable = ("status",)


admin.site.register(UserProfile)
admin.site.register(SavedCar)
