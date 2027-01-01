
from django.contrib import admin
from .models import Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'role',
        'shop_name',
        'phone',
        'status',
        'created_at',
    )

    list_filter = ('role', 'status')
    search_fields = ('user__username', 'shop_name', 'phone')

    actions = ['approve_sellers', 'reject_sellers']

    @admin.action(description='Approve selected sellers')
    def approve_sellers(self, request, queryset):
        queryset.filter(role='seller').update(status='approved')

    @admin.action(description='Reject selected sellers')
    def reject_sellers(self, request, queryset):
        queryset.filter(role='seller').update(status='rejected')
