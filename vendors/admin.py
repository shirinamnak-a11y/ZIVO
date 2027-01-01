from django.contrib import admin

# Register your models here.

from django.contrib import admin
from .models import Vendor


@admin.register(Vendor)
class VendorAdmin(admin.ModelAdmin):

    list_display = (
        'profile',
        'shop_description',
        'created_at',
    )

    search_fields = (
        'profile__user__username',
        'profile__shop_name',
        'profile__user__email',
    )
