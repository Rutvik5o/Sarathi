from django.db import models

# Create your models here.
from django.db import models
from django.db import models
import uuid
from django.contrib.auth.models import User


class SHGRegistration(models.Model):
    # Basic Information
    shg_name = models.CharField(max_length=255, verbose_name="SHG Name")
    person_name = models.CharField(max_length=255, verbose_name="Contact Person Name")

    # Contact Information
    phone_number = models.CharField(max_length=20, verbose_name="Phone Number")
    email = models.EmailField(blank=True, null=True, verbose_name="Email Address")  # Optional

    # Group Details
    formation_date = models.DateField(verbose_name="Date of Formation")
    location = models.CharField(max_length=100, default="Ahmedabad")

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


class Product(models.Model):
    # Update these choices to match your HTML
    CATEGORY_CHOICES = (
        ('crafts', 'Handicrafts & Art'),
        ('food', 'Organic Food & Pickles'),
        ('textile', 'Clothing & Textiles'),
        ('decor', 'Home Decoration'),  # <--- Added this new option
    )

    # Make sure you have this field defined
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='crafts')

    shg = models.ForeignKey(SHGRegistration, on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField()
    stock_quantity = models.IntegerField(default=1,null=True)  # Stores how many items are available
    # Image Fields
    original_image = models.ImageField(upload_to='products/original/')
    processed_image = models.ImageField(upload_to='products/processed/', blank=True, null=True)

    status = models.CharField(max_length=20, default="Available")
    created_at = models.DateTimeField(auto_now_add=True)

    audio_story = models.FileField(upload_to='product_stories/', blank=True, null=True)

    def __str__(self):
        return f"{self.name} ({self.shg.shg_name})"


class Cart(models.Model):
    userid = models.ForeignKey(GeneralUser, on_delete=models.CASCADE)

    # KEEP THIS NAME as 'productid' so your views don't break
    productid = models.ForeignKey(Product, on_delete=models.CASCADE)

    quantity = models.IntegerField()
    totalamount = models.FloatField()


# models.py

 # <--- Add this import at the top


class Order(models.Model):
    user = models.ForeignKey(GeneralUser, on_delete=models.CASCADE)
    total_amount = models.FloatField()
    phone = models.CharField(max_length=15)
    address = models.TextField()
    payment_mode = models.CharField(max_length=50)

    # --- NEW FIELDS ---
    razorpay_order_id = models.CharField(max_length=100, null=True, blank=True)
    transaction_id = models.CharField(max_length=100, null=True, blank=True)  # Stores "pay_..." or "COD-..."
    # ------------------

    status = models.CharField(max_length=20, default="Pending")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order {self.id} - {self.transaction_id}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField()
    price = models.FloatField()  # Price at the time of purchase

    def __str__(self):
        return f"{self.product.name} (x{self.quantity})"

# in myapp/models.py

class WithdrawalRequest(models.Model):
    shg = models.ForeignKey(SHGRegistration, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    bank_name = models.CharField(max_length=100)
    account_number = models.CharField(max_length=50)
    ifsc_code = models.CharField(max_length=20)
    holder_name = models.CharField(max_length=100)
    status = models.CharField(max_length=20, default="Pending") # Pending, Approved
    request_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.shg.shg_name} - {self.amount}"


CATEGORY_CHOICES = (
    ('crafts', 'Handicrafts & Art'),
    ('food', 'Organic Food & Pickles'),
    ('textile', 'Clothing & Textiles'),
    ('decor', 'Home Decoration'),
)


# --- 2. Artisan Showcase Model ---
class ArtisanProduct(models.Model):
    # CHANGE THIS LINE: Use GeneralUser instead of User
    user = models.ForeignKey(GeneralUser, on_delete=models.CASCADE)

    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    product_name = models.CharField(max_length=100)
    location = models.CharField(max_length=100)
    description = models.TextField()
    product_image = models.ImageField(upload_to='artisan_products/')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.full_name} - {self.product_name}"


# --- 3. Connection Request Model ---
class ConnectionRequest(models.Model):
    # FIXED: Changed 'SHG' to 'SHGRegistration' to match your class name above
    shg_profile = models.ForeignKey(SHGRegistration, on_delete=models.CASCADE)

    artisan = models.ForeignKey(ArtisanProduct, on_delete=models.CASCADE)

    status = models.CharField(
        max_length=20,
        choices=[('pending', 'Pending'), ('accepted', 'Accepted')],
        default='pending'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.shg_profile.shg_name} -> {self.artisan.product_name} ({self.status})"