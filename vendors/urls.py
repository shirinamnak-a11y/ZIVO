from django.conf import settings
from django.conf.urls.static import static
from django.urls import path
from . import views

app_name = 'vendors'

urlpatterns = [
    path(
        'seller/orders/',
        views.seller_orders,
        name='seller_orders'
    ),

    path(
        'seller/orders/update/<int:item_id>/',
        views.update_order_status,
        name='update_order_status'
    ),
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
