from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.files.uploadedfile import UploadedFile
from django.utils import timezone
from .models import Car, Enquiry


class CarForm(forms.ModelForm):
    class Meta:
        model = Car
        fields = [
            "name",
            "brand",
            "year",
            "price",
            "category",
            "description",
            "photo",
            "image_url",
            "image_path",
            "mileage",
            "fuel",
            "transmission",
            "seats",
            "featured",
            "is_available",
        ]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
            "photo": forms.ClearableFileInput(attrs={"accept": "image/*"}),
            "year": forms.NumberInput(attrs={"min": 1900, "max": 2100}),
            "price": forms.NumberInput(attrs={"min": 0, "step": "1000"}),
            "image_path": forms.TextInput(attrs={"placeholder": "cars/creta.jpg"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["photo"].help_text = "Upload a vehicle photo (maximum 5 MB)."
        self.fields["is_available"].label = "Available for sale"

    def clean_year(self):
        year = self.cleaned_data["year"]
        if not 1900 <= year <= 2100:
            raise forms.ValidationError("Enter a valid model year.")
        return year

    def clean_price(self):
        price = self.cleaned_data["price"]
        if price <= 0:
            raise forms.ValidationError("Vehicle price must be greater than zero.")
        return price

    def clean_photo(self):
        photo = self.cleaned_data.get("photo")
        if isinstance(photo, UploadedFile) and photo.size > 5 * 1024 * 1024:
            raise forms.ValidationError("Vehicle photos must be 5 MB or smaller.")
        return photo


class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=150, required=True)

    class Meta:
        model = User
        fields = (
            "first_name",
            "last_name",
            "username",
            "email",
            "password1",
            "password2",
        )

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email


class EnquiryForm(forms.ModelForm):
    class Meta:
        model = Enquiry
        fields = [
            "full_name",
            "email",
            "phone",
            "car",
            "enquiry_type",
            "preferred_date",
            "preferred_time",
            "message",
        ]
        widgets = {
            "full_name": forms.TextInput(attrs={"placeholder": "Your full name"}),
            "email": forms.EmailInput(attrs={"placeholder": "you@example.com"}),
            "phone": forms.TextInput(attrs={"placeholder": "+91"}),
            "preferred_date": forms.DateInput(attrs={"type": "date"}),
            "preferred_time": forms.TimeInput(attrs={"type": "time"}),
            "message": forms.Textarea(
                attrs={"rows": 4, "placeholder": "Anything we should know?"}
            ),
        }
        labels = {
            "car": "Vehicle of interest",
            "preferred_date": "Preferred date",
            "preferred_time": "Preferred time",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["car"].queryset = Car.objects.filter(is_available=True)
        self.fields["car"].required = False

    def clean_phone(self):
        phone = self.cleaned_data["phone"]
        digits = "".join(ch for ch in phone if ch.isdigit())
        if len(digits) < 10:
            raise forms.ValidationError(
                "Enter a valid phone number with at least 10 digits."
            )
        return phone

    def clean_preferred_date(self):
        preferred_date = self.cleaned_data.get("preferred_date")
        if preferred_date and preferred_date < timezone.localdate():
            raise forms.ValidationError("Choose today or a future date.")
        return preferred_date
