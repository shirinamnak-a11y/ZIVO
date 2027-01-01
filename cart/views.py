
from decimal import Decimal

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.utils import timezone
from django.db.models import Prefetch

from products.models import Product, ProductOffer


# -----------------------------------------
# ADD TO CART
# -----------------------------------------

@require_POST
def add_to_cart(request, product_id):

    product = get_object_or_404(
        Product,
        id=product_id,
        status='approved'
    )

    if product.stock <= 0:
        messages.error(request, 'This product is out of stock.')
        return redirect('products:product_detail', pk=product.id)

    try:
        quantity = int(request.POST.get('quantity', 1))
    except (ValueError, TypeError):
        quantity = 1

    if quantity < 1:
        quantity = 1

    cart = request.session.get('cart', {})

    product_id = str(product.id)

    current_quantity = int(cart.get(product_id, 0))

    remaining_stock = product.stock - current_quantity

    if remaining_stock <= 0:
        messages.warning(
            request,
            'You have already added the available stock to your cart.'
        )
        return redirect('cart:cart_detail')

    if quantity > remaining_stock:
        quantity = remaining_stock

        messages.warning(
            request,
            f'Only {remaining_stock} more item(s) can be added.'
        )

    cart[product_id] = current_quantity + quantity

    request.session['cart'] = cart
    request.session.modified = True

    messages.success(
        request,
        'Product added to cart successfully!'
    )

    return redirect('cart:cart_detail')


# -----------------------------------------
# CART DETAILS WITH OFFERS
# -----------------------------------------

def cart_detail(request):

    cart = request.session.get('cart', {})

    cart_items = []

    subtotal = Decimal('0.00')
    total = Decimal('0.00')
    total_savings = Decimal('0.00')

    now = timezone.now()

    active_offers = ProductOffer.objects.filter(
        is_active=True,
        start_date__lte=now,
        end_date__gte=now,
        discount_percentage__gte=1,
        discount_percentage__lte=100
    ).order_by('-discount_percentage')

    products = Product.objects.filter(
        id__in=cart.keys(),
        status='approved'
    ).prefetch_related(
        Prefetch(
            'offers',
            queryset=active_offers,
            to_attr='current_offers'
        )
    )

    valid_cart = {}

    for product in products:

        product_id = str(product.id)

        try:
            quantity = int(cart.get(product_id, 0))
        except (ValueError, TypeError):
            continue

        if quantity <= 0 or product.stock <= 0:
            continue

        # Prevent cart quantity from exceeding stock
        if quantity > product.stock:
            quantity = product.stock

        valid_cart[product_id] = quantity

        # Original price
        original_price = product.price

        # Find the highest valid offer
        active_offer = (
            product.current_offers[0]
            if product.current_offers
            else None
        )

        # Apply discount
        if active_offer:

            unit_price = active_offer.discounted_price

        else:

            unit_price = original_price

        # Calculate item amounts
        original_total = original_price * quantity

        item_total = unit_price * quantity

        item_savings = original_total - item_total

        cart_items.append({

            'product': product,

            'quantity': quantity,

            'active_offer': active_offer,

            'original_price': original_price,

            'unit_price': unit_price,

            'original_total': original_total,

            'total_price': item_total,

            'savings': item_savings,

        })

        subtotal += original_total

        total += item_total

        total_savings += item_savings

    # Remove unavailable or deleted products
    # from the session cart
    if valid_cart != cart:
        request.session['cart'] = valid_cart
        request.session.modified = True

    return render(
        request,
        'cart/cart.html',
        {
            'cart_items': cart_items,
            'subtotal': subtotal,
            'total': total,
            'total_savings': total_savings,
        }
    )
