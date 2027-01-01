
from django.contrib import admin
from .models import Product, ProductOffer, Wishlist, ProductReview


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'name',
        'price',
        'category',
        'stock',
        'status',
        'seller',
        'created_at',
    )

    list_display_links = ('name',)

    list_filter = ('status', 'category', 'created_at')

    search_fields = (
        'name',
        'description',
        'seller__username',
    )

    list_editable = ('status',)

    readonly_fields = ('created_at', 'updated_at')

    ordering = ('-created_at',)

    actions = ['approve_products', 'reject_products']

    @admin.action(description='Approve selected products')
    def approve_products(self, request, queryset):
        updated = queryset.update(status='approved')
        self.message_user(
            request,
            f'{updated} product(s) approved successfully.'
        )

    @admin.action(description='Reject selected products')
    def reject_products(self, request, queryset):
        updated = queryset.update(status='rejected')
        self.message_user(
            request,
            f'{updated} product(s) rejected.'
        )


@admin.register(ProductOffer)
class ProductOfferAdmin(admin.ModelAdmin):

    list_display = (
        'product',
        'discount_percentage',
        'start_date',
        'end_date',
        'is_active',
    )

    list_filter = (
        'is_active',
        'start_date',
        'end_date',
    )

    search_fields = ('product__name',)

    ordering = ('-start_date',)

    list_per_page = 20

    def has_module_permission(self, request):
        return request.user.is_superuser

    def has_add_permission(self, request):
        return request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser


ProductOffer._meta.verbose_name = "Flash Sale"
ProductOffer._meta.verbose_name_plural = "Flash Sales"


@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'user',
        'product',
        'created_at',
    )

    search_fields = (
        'user__username',
        'product__name',
    )

    list_filter = ('created_at',)

    readonly_fields = ('created_at',)


@admin.register(ProductReview)
class ProductReviewAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'product',
        'rating',
        'created_at',
    )

    list_filter = ('rating', 'created_at')

    search_fields = (
        'user__username',
        'product__name',
        'comment',
    )
