
from django.shortcuts import render
from django.utils import timezone
from django.db.models import Prefetch

from products.models import Product, ProductOffer, Wishlist


def home(request):
    now = timezone.now()

    # Get currently active offers
    active_offers = ProductOffer.objects.filter(
        is_active=True,
        start_date__lte=now,
        end_date__gte=now,
        discount_percentage__gt=0,
        discount_percentage__lte=100
    ).order_by('-start_date')

    # Get approved products
    products = list(
        Product.objects.filter(
            status='approved'
        ).prefetch_related(
            Prefetch(
                'offers',
                queryset=active_offers,
                to_attr='current_offers'
            )
        ).order_by('-created_at')[:12]
    )

    for product in products:
        product.active_offer = (
            product.current_offers[0]
            if product.current_offers
            else None
        )

    # Get approved Flash Sale products
    flash_offers = active_offers.filter(
        is_flash_sale=True
    )

    flash_sale_products = list(
        Product.objects.filter(
            status='approved',
            offers__is_flash_sale=True,
            offers__is_active=True,
            offers__start_date__lte=now,
            offers__end_date__gte=now,
            offers__discount_percentage__gt=0,
            offers__discount_percentage__lte=100
        ).distinct().prefetch_related(
            Prefetch(
                'offers',
                queryset=flash_offers,
                to_attr='current_offers'
            )
        ).order_by('-created_at')[:8]
    )

    for product in flash_sale_products:
        product.active_offer = (
            product.current_offers[0]
            if product.current_offers
            else None
        )

    # Wishlist
    wishlist_product_ids = set()

    if request.user.is_authenticated:
        all_products = products + flash_sale_products

        wishlist_product_ids = set(
            Wishlist.objects.filter(
                user=request.user,
                product__in=all_products
            ).values_list('product_id', flat=True)
        )

    return render(
        request,
        'config/home.html',
        {
            'products': products,
            'flash_sale_products': flash_sale_products,
            'wishlist_product_ids': wishlist_product_ids,
            'next_url': request.get_full_path(),
        }
    )
