
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .forms import (
    CustomerRegisterForm,
    SellerRegisterForm,
    LoginForm
)

from .models import Profile


# CUSTOMER REGISTRATION
def customer_register(request):

    if request.method == 'POST':
        form = CustomerRegisterForm(request.POST)

        if form.is_valid():
            user = form.save()

            messages.success(
                request,
                "Registration successful!"
            )

            login(request, user)

            return redirect('home')

    else:
        form = CustomerRegisterForm()

    return render(
        request,
        'accounts/customer_register.html',
        {'form': form}
    )


# SELLER REGISTRATION
def seller_register(request):

    if request.method == 'POST':
        form = SellerRegisterForm(request.POST)

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Seller registration successful. Wait for admin approval."
            )

            return redirect('accounts:login')

    else:
        form = SellerRegisterForm()

    return render(
        request,
        'accounts/seller_register.html',
        {'form': form}
    )


# USER LOGIN

# USER LOGIN
def user_login(request):

    if request.method == 'POST':

        form = LoginForm(request, data=request.POST)

        if form.is_valid():

            user = form.get_user()

            # ADMIN LOGIN
            if user.username == "admin" and user.is_staff and user.is_superuser:
                login(request, user)
                return redirect('admin:index')

            # CUSTOMER AND SELLER LOGIN
            try:
                profile = user.zivo_profile

            except Profile.DoesNotExist:
                messages.error(
                    request,
                    "Your account profile was not found. Contact the administrator."
                )
                return redirect('accounts:login')

            if profile.role == 'seller' and profile.status != 'approved':
                login(request, user)
                return redirect('accounts:pending_approval')

            login(request, user)

            return redirect('accounts:dashboard')

    else:
        form = LoginForm()

    return render(
        request,
        'accounts/login.html',
        {'form': form}
    )


# MAIN DASHBOARD
@login_required
def dashboard(request):

    try:
        profile = request.user.zivo_profile

    except Profile.DoesNotExist:
        messages.error(request, "Profile not found.")
        return redirect('accounts:login')

    if profile.role == 'seller':

        if profile.status != 'approved':
            return redirect('accounts:pending_approval')

        return redirect('accounts:seller_dashboard')

    return render(
        request,
        'accounts/dashboard.html',
        {'profile': profile}
    )


# SELLER DASHBOARD
@login_required
def seller_dashboard(request):

    try:
        profile = request.user.zivo_profile

    except Profile.DoesNotExist:
        return redirect('accounts:login')

    if profile.role != 'seller':
        return redirect('accounts:dashboard')

    if profile.status != 'approved':
        return redirect('accounts:pending_approval')

    return render(
        request,
        'accounts/seller_dashboard.html',
        {'profile': profile}
    )


# PENDING APPROVAL
@login_required
def pending_approval(request):

    try:
        profile = request.user.zivo_profile

    except Profile.DoesNotExist:
        return redirect('accounts:login')

    if profile.role != 'seller':
        return redirect('accounts:dashboard')

    if profile.status == 'approved':
        return redirect('accounts:seller_dashboard')

    return render(
        request,
        'accounts/pending_approval.html',
        {'profile': profile}
    )


# LOGOUT
def user_logout(request):

    logout(request)

    return redirect('home')
