
from django.shortcuts import render, redirect, get_object_or_404
from django.db import transaction
from decimal import Decimal, InvalidOperation
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.contrib import messages

from .models import Order, OrderItem
from products.models import Product


@login_required
def checkout(request):

    cart = request.session.get('cart', {})

    if not cart:
        messages.error(request, 'Your cart is empty.')
        return redirect('cart:cart_detail')

    total = Decimal('0.00')
    cart_items = []

    for product_id, item in cart.items():

        product = get_object_or_404(Product, id=product_id)

        try:
            if isinstance(item, dict):
                quantity = int(item.get('quantity', 1))
            else:
                quantity = int(item)

            if quantity <= 0:
                continue

        except (ValueError, TypeError):
            messages.error(request, 'Invalid cart quantity.')
            return redirect('cart:cart_detail')

        price = Decimal(str(product.price))

        total += price * quantity

        cart_items.append({
            'product': product,
            'quantity': quantity,
            'price': price,
        })

    if not cart_items:
        return redirect('cart:cart_detail')

    context = {
        'total': total,
        'cart_items': cart_items,
    }

    if request.method == 'POST':

        customer_name = request.POST.get(
            'customer_name', ''
        ).strip()

        phone = request.POST.get(
            'phone', ''
        ).strip()

        address = request.POST.get(
            'address', ''
        ).strip()

        payment_method = request.POST.get(
            'payment_method', 'cod'
        ).strip()

        if not customer_name or not phone or not address:
            context['error'] = 'Please fill in all delivery details.'
            return render(request, 'orders/checkout.html', context)

        if payment_method not in ['cod', 'upi', 'card', 'netbanking']:
            context['error'] = 'Please select a valid payment method.'
            return render(request, 'orders/checkout.html', context)

        # Online payment requires gateway verification.
        # Do not create an unpaid online order yet.
        if payment_method != 'cod':
            context['error'] = (
                'Online payment is not connected yet. '
                'Please select Cash on Delivery.'
            )
            return render(request, 'orders/checkout.html', context)

        with transaction.atomic():

            order = Order.objects.create(
                user=request.user,
                customer_name=customer_name,
                phone=phone,
                address=address,
                total_amount=total,
                payment_method='cod',
                payment_status='pending',
                status='pending',
            )

            for item in cart_items:

                OrderItem.objects.create(
                    order=order,
                    product=item['product'],
                    quantity=item['quantity'],
                    price=item['price'],
                )

        request.session['cart'] = {}
        request.session.modified = True

        return redirect(
            'orders:order_success',
            order_id=order.id
        )

    return render(
        request,
        'orders/checkout.html',
        context
    )


@login_required
def order_success(request, order_id):

    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user
    )

    return render(
        request,
        'orders/order_success.html',
        {'order': order}
    )


@login_required
def order_history(request):

    orders = Order.objects.filter(
        user=request.user
    ).order_by('-created_at')

    return render(
        request,
        'orders/order_history.html',
        {'orders': orders}
    )


@login_required
def order_detail(request, order_id):

    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user
    )

    return render(
        request,
        'orders/order_detail.html',
        {'order': order}
    )


@login_required
@require_POST
def cancel_order(request, order_id):

    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user
    )

    if order.status == 'pending':

        order.status = 'cancelled'

        order.save(update_fields=['status'])

        messages.success(
            request,
            'Your order has been cancelled successfully.'
        )

    else:

        messages.error(
            request,
            'Only pending orders can be cancelled.'
        )

    return redirect('orders:order_history')
