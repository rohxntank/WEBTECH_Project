from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="index"),
    path("cars/", views.cars, name="cars"),
    path("cars/<int:pk>/", views.car_detail, name="car_detail"),
    path("saved/", views.wishlist, name="wishlist"),
    path("saved/<int:pk>/toggle/", views.toggle_saved_car, name="toggle_saved_car"),
    path("compare/", views.compare, name="compare"),
    path("compare/<int:pk>/add/", views.compare_add, name="compare_add"),
    path("compare/<int:pk>/remove/", views.compare_remove, name="compare_remove"),
    path("contact/", views.contact, name="contact"),
    path("enquiry/success/", views.enquiry_success, name="enquiry_success"),
    path("signup/", views.signup, name="signup"),
    path("login/", views.user_login, name="login"),
    path("logout/", views.user_logout, name="logout"),
    path("staff/", views.dashboard, name="dashboard"),
    path("staff/inventory/template/", views.car_import_template, name="car_import_template"),
    path("staff/inventory/import/", views.car_import, name="car_import"),
    path("staff/inventory/import/errors.csv", views.car_import_error_report, name="car_import_error_report"),
    path("inventory/", views.car_list, name="car_list"),
    path("inventory/add/", views.car_create, name="car_create"),
    path("inventory/<int:pk>/edit/", views.car_update, name="car_update"),
    path("inventory/<int:pk>/delete/", views.car_delete, name="car_delete"),
    path(
        "inventory/<int:pk>/availability/",
        views.car_toggle_availability,
        name="car_toggle_availability",
    ),
    path("staff/enquiries/", views.enquiry_list, name="enquiry_list"),
    path(
        "staff/enquiries/<int:pk>/status/", views.enquiry_update, name="enquiry_update"
    ),
]
