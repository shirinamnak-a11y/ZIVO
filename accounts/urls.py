
from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('register/customer/', views.customer_register, name='customer_register'),
    path('register/seller/', views.seller_register, name='seller_register'),
    path('login/', views.user_login, name='login'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('seller-dashboard/', views.seller_dashboard, name='seller_dashboard'),
    path('pending-approval/', views.pending_approval, name='pending_approval'),
    path('logout/', views.user_logout, name='logout'),
]
