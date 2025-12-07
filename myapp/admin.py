from django.contrib import admin
from django.utils.html import format_html
from .models import *

# ==========================================
# 1. SHG REGISTRATION ADMIN
# ==========================================
@admin.register(SHGRegistration)
class SHGRegistrationAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'shg_name', 'person_name', 'location',
        'phone_number', 'email', 'male_members',
        'female_members', 'formation_date', 'created_at'
    )
    search_fields = ('shg_name', 'person_name', 'phone_number', 'location')
    list_filter = ('formation_date', 'created_at', 'location')
    list_per_page = 20


# ==========================================
# 2. GENERAL USER (BUYER) ADMIN
# ==========================================
@admin.register(GeneralUser)
class GeneralUserAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'full_name', 'email', 'phone_number',
        'city', 'pincode', 'created_at'
    )
    search_fields = ('full_name', 'email', 'phone_number')
    list_filter = ('city', 'created_at')


# ==========================================
# 3. PRODUCT ADMIN
# ==========================================
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'display_image', 'name', 'get_shg_name', 'category',
        'price', 'stock_quantity', 'status', 'has_audio', 'created_at'
    )
    list_filter = ('category', 'status', 'created_at')
    search_fields = ('name', 'description', 'shg__shg_name')
    list_editable = ('price', 'stock_quantity', 'status')

    def get_shg_name(self, obj):
        return obj.shg.shg_name
    get_shg_name.short_description = 'SHG Name'

    def display_image(self, obj):
        if obj.processed_image:
            return format_html('<img src="{}" width="50" height="50" style="border-radius:5px; object-fit:cover;" />', obj.processed_image.url)
        elif obj.original_image:
            return format_html('<img src="{}" width="50" height="50" style="border-radius:5px; object-fit:cover;" />', obj.original_image.url)
        return "No Image"
    display_image.short_description = 'Image'

    def has_audio(self, obj):
        return bool(obj.audio_story)
    has_audio.boolean = True
    has_audio.short_description = 'Audio Story?'


# ==========================================
# 4. CART ADMIN
# ==========================================
@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('id', 'get_user', 'get_product', 'quantity', 'totalamount')
    search_fields = ('userid__full_name', 'productid__name')

    def get_user(self, obj):
        return obj.userid.full_name
    get_user.short_description = 'User'

    def get_product(self, obj):
        return obj.productid.name
    get_product.short_description = 'Product'


# ==========================================
# 5. ORDER ITEM INLINE (Visible inside Order)
# ==========================================
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('product', 'quantity', 'price')
    can_delete = False


# ==========================================
# 6. ORDER ADMIN
# ==========================================
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'transaction_id', 'get_user_name', 'phone',
        'total_amount', 'payment_mode', 'status', 'created_at'
    )
    list_filter = ('payment_mode', 'status', 'created_at')
    search_fields = ('transaction_id', 'phone', 'user__full_name', 'user__email')
    list_editable = ('status',)
    inlines = [OrderItemInline]

    def get_user_name(self, obj):
        return obj.user.full_name
    get_user_name.short_description = 'Customer'


# ==========================================
# 7. ORDER ITEMS (Raw Table View)
# ==========================================
@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'order', 'product', 'quantity', 'price')
    list_filter = ('product',)


# ==========================================
# 8. WITHDRAWAL REQUEST ADMIN (New)
# ==========================================
@admin.register(WithdrawalRequest)
class WithdrawalRequestAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'get_shg_name', 'amount', 'bank_name',
        'account_number', 'holder_name', 'status', 'request_date'
    )
    list_filter = ('status', 'request_date')
    search_fields = ('shg__shg_name', 'account_number', 'holder_name')
    list_editable = ('status',)  # Admin can Approve/Reject directly here

    def get_shg_name(self, obj):
        return obj.shg.shg_name
    get_shg_name.short_description = 'SHG Name'


# ==========================================
# 9. ARTISAN PRODUCT ADMIN (New)
# ==========================================
@admin.register(ArtisanProduct)
class ArtisanProductAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'display_image', 'get_user', 'product_name',
        'category', 'location', 'created_at'
    )
    list_filter = ('category', 'location', 'created_at')
    search_fields = ('product_name', 'user__full_name', 'location', 'description')

    def get_user(self, obj):
        return obj.user.full_name
    get_user.short_description = 'Artisan Name'

    def display_image(self, obj):
        if obj.product_image:
            return format_html('<img src="{}" width="50" height="50" style="border-radius:5px; object-fit:cover;" />', obj.product_image.url)
        return "No Image"
    display_image.short_description = 'Photo'


# ==========================================
# 10. CONNECTION REQUEST ADMIN (New)
# ==========================================
@admin.register(ConnectionRequest)
class ConnectionRequestAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'get_shg', 'get_artisan', 'get_artisan_product',
        'status', 'created_at'
    )
    list_filter = ('status', 'created_at')
    search_fields = ('shg_profile__shg_name', 'artisan__user__full_name')
    list_editable = ('status',)

    def get_shg(self, obj):
        return obj.shg_profile.shg_name
    get_shg.short_description = 'SHG Name'

    def get_artisan(self, obj):
        return obj.artisan.user.full_name
    get_artisan.short_description = 'Artisan Name'

    def get_artisan_product(self, obj):
        return obj.artisan.product_name
    get_artisan_product.short_description = 'Interested Product'