
from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .models import (
    Product,
    ProductOffer,
    Wishlist,
    ProductReview,
)

from .forms import (
    ProductForm,
    ProductReviewForm,
    FlashSaleForm,
)


# =====================================================
# 1. PERMISSION FUNCTIONS
# =====================================================

def is_admin(user):
    return (
        user.is_authenticated
        and user.is_active
        and (user.is_staff or user.is_superuser)
    )


def is_approved_seller(user):

    if not user.is_authenticated or not user.is_active:
        return False

    if is_admin(user):
        return True

    profile = getattr(user, 'zivo_profile', None)

    return (
        profile is not None
        and profile.role == 'seller'
        and profile.status == 'approved'
    )


def approved_seller_required(view_func):

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):

        if not request.user.is_authenticated:
            return redirect('accounts:login')

        if not is_approved_seller(request.user):
            raise PermissionDenied(
                'Only approved sellers can access this page.'
            )

        return view_func(request, *args, **kwargs)

    return wrapper


def admin_required(view_func):

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):

        if not request.user.is_authenticated:
            return redirect('accounts:login')

        if not is_admin(request.user):
            raise PermissionDenied(
                'Only administrators can manage Flash Sales.'
            )

        return view_func(request, *args, **kwargs)

    return wrapper


# =====================================================
# 2. PRODUCT LIST
# =====================================================

def product_list(request):

    products = Product.objects.filter(
        status='approved'
    ).order_by('-created_at')

    search = request.GET.get('search', '').strip()
    category = request.GET.get('category', '').strip()

    if search:
        products = products.filter(
            Q(name__icontains=search)
            | Q(description__icontains=search)
            | Q(category__icontains=search)
        )

    if category:
        products = products.filter(
            category__iexact=category
        )

    now = timezone.now()

    active_offers = ProductOffer.objects.filter(
        is_active=True,
        is_flash_sale=True,
        start_date__lte=now,
        end_date__gte=now,
        product__status='approved'
    ).select_related('product')

    offer_map = {
        offer.product_id: offer
        for offer in active_offers
        if offer.is_currently_valid
    }

    for product in products:
        product.active_offer = offer_map.get(product.pk)

    return render(
        request,
        'products/product_list.html',
        {
            'products': products,
            'search': search,
            'category': category,
        }
    )


# =====================================================
# 3. PRODUCT DETAIL
# =====================================================

def product_detail(request, pk):

    product = get_object_or_404(
        Product,
        pk=pk,
        status='approved'
    )

    now = timezone.now()

    offer = ProductOffer.objects.filter(
        product=product,
        is_active=True,
        is_flash_sale=True,
        start_date__lte=now,
        end_date__gte=now
    ).order_by('-created_at').first()

    if offer and not offer.is_currently_valid:
        offer = None

    reviews = ProductReview.objects.filter(
        product=product
    ).select_related('user')

    is_wishlisted = False

    if request.user.is_authenticated:
        is_wishlisted = Wishlist.objects.filter(
            user=request.user,
            product=product
        ).exists()

    return render(
        request,
        'products/product_detail.html',
        {
            'product': product,
            'offer': offer,
            'reviews': reviews,
            'is_wishlisted': is_wishlisted,
            'review_form': ProductReviewForm(),
        }
    )


# =====================================================
# 4. SELLER PRODUCT DASHBOARD
# =====================================================

@login_required
@approved_seller_required
def seller_products(request):

    if is_admin(request.user):
        products = Product.objects.all().order_by('-created_at')
    else:
        products = Product.objects.filter(
            seller=request.user
        ).order_by('-created_at')

    return render(
        request,
        'products/seller_products.html',
        {'products': products}
    )


# =====================================================
# 5. ADD PRODUCT
# =====================================================

@login_required
@approved_seller_required
def add_product(request):

    if request.method == 'POST':

        form = ProductForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():

            product = form.save(commit=False)
            product.seller = request.user
            product.status = 'pending'
            product.save()

            messages.success(
                request,
                'Your product has been submitted for admin approval.'
            )

            return redirect('products:seller_products')

    else:
        form = ProductForm()

    return render(
        request,
        'products/add_product.html',
        {'form': form}
    )


# =====================================================
# 6. EDIT PRODUCT
# =====================================================

@login_required
@approved_seller_required
def edit_product(request, pk):

    if is_admin(request.user):

        product = get_object_or_404(
            Product,
            pk=pk
        )

    else:

        product = get_object_or_404(
            Product,
            pk=pk,
            seller=request.user
        )

    if request.method == 'POST':

        form = ProductForm(
            request.POST,
            request.FILES,
            instance=product
        )

        if form.is_valid():

            updated_product = form.save(commit=False)

            if not is_admin(request.user):
                updated_product.status = 'pending'

            updated_product.save()

            messages.success(
                request,
                'Product updated successfully.'
            )

            return redirect('products:seller_products')

    else:

        form = ProductForm(
            instance=product
        )

    return render(
        request,
        'products/edit_product.html',
        {
            'form': form,
            'product': product,
        }
    )


# =====================================================
# 7. DELETE PRODUCT
# =====================================================

@login_required
@approved_seller_required
@require_POST
def delete_product(request, pk):

    if is_admin(request.user):

        product = get_object_or_404(
            Product,
            pk=pk
        )

    else:

        product = get_object_or_404(
            Product,
            pk=pk,
            seller=request.user
        )

    product.delete()

    messages.success(
        request,
        'Product deleted successfully.'
    )

    return redirect('products:seller_products')


# =====================================================
# 8. WISHLIST
# =====================================================

@login_required
def wishlist(request):

    wishlist_items = Wishlist.objects.filter(
        user=request.user
    ).select_related('product')

    return render(
        request,
        'products/wishlist.html',
        {'wishlist_items': wishlist_items}
    )


@login_required
@require_POST
def toggle_wishlist(request, product_id):

    product = get_object_or_404(
        Product,
        pk=product_id,
        status='approved'
    )

    item = Wishlist.objects.filter(
        user=request.user,
        product=product
    ).first()

    if item:

        item.delete()

        messages.success(
            request,
            'Removed from wishlist.'
        )

    else:

        Wishlist.objects.create(
            user=request.user,
            product=product
        )

        messages.success(
            request,
            'Added to wishlist.'
        )

    return redirect(
        'products:product_detail',
        pk=product.pk
    )


# =====================================================
# 9. ADD PRODUCT REVIEW
# =====================================================

@login_required
@require_POST
def add_review(request, product_id):

    product = get_object_or_404(
        Product,
        pk=product_id,
        status='approved'
    )

    form = ProductReviewForm(request.POST)

    if form.is_valid():

        review, created = ProductReview.objects.update_or_create(
            user=request.user,
            product=product,
            defaults={
                'rating': form.cleaned_data['rating'],
                'comment': form.cleaned_data['comment'],
            }
        )

        if created:

            messages.success(
                request,
                'Review added successfully.'
            )

        else:

            messages.success(
                request,
                'Your review was updated.'
            )

    else:

        messages.error(
            request,
            'Please check your review details.'
        )

    return redirect(
        'products:product_detail',
        pk=product.pk
    )


# =====================================================
# 10. EDIT OWN REVIEW
# =====================================================

@login_required
def edit_review(request, review_id):

    review = get_object_or_404(
        ProductReview,
        pk=review_id,
        user=request.user
    )

    if request.method == 'POST':

        form = ProductReviewForm(
            request.POST,
            instance=review
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                'Review updated successfully.'
            )

            return redirect(
                'products:product_detail',
                pk=review.product.pk
            )

    else:

        form = ProductReviewForm(
            instance=review
        )

    return render(
        request,
        'products/edit_review.html',
        {
            'form': form,
            'review': review,
        }
    )


# =====================================================
# 11. DELETE OWN REVIEW
# =====================================================

@login_required
@require_POST
def delete_review(request, review_id):

    review = get_object_or_404(
        ProductReview,
        pk=review_id,
        user=request.user
    )

    product_id = review.product.pk

    review.delete()

    messages.success(
        request,
        'Review deleted successfully.'
    )

    return redirect(
        'products:product_detail',
        pk=product_id
    )


# =====================================================
# 12. FLASH SALE MANAGEMENT - ADMIN ONLY
# =====================================================

@admin_required
def flash_sales(request):

    offers = ProductOffer.objects.filter(
        is_flash_sale=True
    ).select_related(
        'product'
    ).order_by('-created_at')

    if request.method == 'POST':

        form = FlashSaleForm(
            request.POST,
            user=request.user
        )

        if form.is_valid():

            offer = form.save(commit=False)

            offer.is_flash_sale = True
            offer.is_active = True

            offer.save()

            messages.success(
                request,
                'Flash sale created successfully.'
            )

            return redirect(
                'products:manage_flash_sales'
            )

    else:

        form = FlashSaleForm(
            user=request.user
        )

    return render(
        request,
        'products/flash_sales.html',
        {
            'form': form,
            'offers': offers,
            'can_manage_flash_sales': True,
        }
    )


# =====================================================
# 13. EDIT FLASH SALE - ADMIN ONLY
# =====================================================

@admin_required
def edit_flash_sale(request, offer_id):

    offer = get_object_or_404(
        ProductOffer,
        pk=offer_id,
        is_flash_sale=True
    )

    if request.method == 'POST':

        form = FlashSaleForm(
            request.POST,
            instance=offer,
            user=request.user
        )

        if form.is_valid():

            updated_offer = form.save(commit=False)

            updated_offer.is_flash_sale = True

            updated_offer.save()

            messages.success(
                request,
                'Flash sale updated successfully.'
            )

            return redirect(
                'products:manage_flash_sales'
            )

    else:

        form = FlashSaleForm(
            instance=offer,
            user=request.user
        )

    return render(
        request,
        'products/edit_flash_sale.html',
        {
            'form': form,
            'offer': offer,
            'can_manage_flash_sales': True,
        }
    )


# =====================================================
# 14. DELETE FLASH SALE - ADMIN ONLY
# =====================================================

@admin_required
@require_POST
def delete_flash_sale(request, offer_id):

    offer = get_object_or_404(
        ProductOffer,
        pk=offer_id,
        is_flash_sale=True
    )

    offer.delete()

    messages.success(
        request,
        'Flash sale deleted successfully.'
    )

    return redirect(
        'products:manage_flash_sales'
    )
