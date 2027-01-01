
from django.urls import path
from . import views

app_name = 'products'

urlpatterns = [

    # Product listing
    path('', views.product_list, name='product_list'),

    # Seller dashboard
    path('seller/', views.seller_products, name='seller_products'),

    # Add product
    path('seller/add/', views.add_product, name='add_product'),

    # Edit product
    path('seller/edit/<int:pk>/', views.edit_product, name='edit_product'),

    # Delete product
    path('seller/delete/<int:pk>/', views.delete_product, name='delete_product'),

    # Product details
    path('detail/<int:pk>/', views.product_detail, name='product_detail'),
    path('product/<int:pk>/', views.product_detail, name='product_detail_legacy'),

    # Wishlist
    path('wishlist/', views.wishlist, name='wishlist'),
    path('wishlist/toggle/<int:product_id>/', views.toggle_wishlist, name='toggle_wishlist'),

    # Reviews
    path('review/add/<int:product_id>/', views.add_review, name='add_review'),
    path('review/edit/<int:review_id>/', views.edit_review, name='edit_review'),
    path('review/delete/<int:review_id>/', views.delete_review, name='delete_review'),

    # Flash Sales
    path('flash-sales/', views.flash_sales, name='manage_flash_sales'),
    path('flash-sales/edit/<int:offer_id>/', views.edit_flash_sale, name='edit_flash_sale'),
    path('flash-sales/delete/<int:offer_id>/', views.delete_flash_sale, name='delete_flash_sale'),
]
