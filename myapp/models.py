from django.db import models

# Create your models here.
from django.db import models
from django.db import models


class SHGRegistration(models.Model):
    # Basic Information
    shg_name = models.CharField(max_length=255, verbose_name="SHG Name")
    person_name = models.CharField(max_length=255, verbose_name="Contact Person Name")

    # Contact Information
    phone_number = models.CharField(max_length=20, verbose_name="Phone Number")
    email = models.EmailField(blank=True, null=True, verbose_name="Email Address")  # Optional

    # Group Details
    formation_date = models.DateField(verbose_name="Date of Formation")

    # Member Counts (Stored as CharField to accept words like 'Char', 'Four', etc.)
    male_members = models.CharField(max_length=100, verbose_name="Male Members Count")
    female_members = models.CharField(max_length=100, verbose_name="Female Members Count")

    # Description
    description = models.TextField(verbose_name="About Business/Activity")

    # Timestamps (Good practice to track when entry was made)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.shg_name} - {self.person_name}"

    class Meta:
        verbose_name = "SHG Registration"
        verbose_name_plural = "SHG Registrations"


class GeneralUser(models.Model): #registser user
    # Personal Details
    full_name = models.CharField(max_length=255, verbose_name="Full Name")
    email = models.EmailField(unique=True, verbose_name="Email Address")
    phone_number = models.CharField(max_length=15, verbose_name="Phone Number")

    # Address for Delivery (Ecommerce specific)
    address = models.TextField(verbose_name="Delivery Address")
    city = models.CharField(max_length=100, verbose_name="City")
    pincode = models.CharField(max_length=10, verbose_name="Pincode")

    # Security
    password = models.CharField(max_length=255, verbose_name="Password")
    # Note: In a real production app, use Django's User model for hashing.
    # This stores raw text for this specific assignment format.

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.full_name

    class Meta:
        verbose_name = "E-Commerce User"
        verbose_name_plural = "E-Commerce Users"