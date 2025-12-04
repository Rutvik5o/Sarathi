from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import *


class SHGRegistrationAdmin(admin.ModelAdmin):
    # Columns to show in the list view
    list_display = ('shg_name', 'person_name', 'phone_number','email','male_members','female_members','description', 'formation_date', 'created_at')

    # Fields you can click to view details
    list_display_links = ('shg_name', 'person_name')

    # Add a search bar for these fields
    search_fields = ('shg_name', 'person_name', 'phone_number', 'email')

    # Add filters on the right side
    list_filter = ('formation_date', 'created_at')

    # Number of items per page
    list_per_page = 25

admin.site.register(SHGRegistration, SHGRegistrationAdmin)



class GeneralUserAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'email', 'phone_number', 'city', 'created_at')
    search_fields = ('full_name', 'email', 'phone_number')
    list_filter = ('city', 'created_at')

admin.site.register(GeneralUser, GeneralUserAdmin)


