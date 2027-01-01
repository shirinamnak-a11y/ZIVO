
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST

from orders.models import OrderItem



@login_required
def seller_orders(request):

    orders = (
        OrderItem.objects
        .filter(product__seller=request.user)
        .select_related('order', 'product')
        .order_by('-order__created_at')
    )

    grouped_orders = {}

    for item in orders:
        key = (item.order_id, item.product_id)

        if key not in grouped_orders:
            grouped_orders[key] = {
                'id': item.id,
                'order': item.order,
                'product': item.product,
                'quantity': item.quantity,
                'price': item.price,
            }
        else:
            grouped_orders[key]['quantity'] += item.quantity

    return render(request, 'vendors/seller_orders.html', {
        'orders': grouped_orders.values(),
    })


@login_required
@require_POST
def update_order_status(request, item_id):

    order_item = get_object_or_404(
        OrderItem,
        id=item_id,
        product__seller=request.user
    )

    new_status = request.POST.get('status')

    allowed_statuses = [
        'pending',
        'confirmed',
        'shipped',
        'delivered',
        'cancelled',
    ]

    if new_status in allowed_statuses:

        order_item.order.status = new_status
        order_item.order.save(update_fields=['status'])

        messages.success(
            request,
            'Order status updated successfully!'
        )

    else:
        messages.error(request, 'Invalid order status.')

    return redirect('vendors:seller_orders')
