
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import AuthenticationForm
from .models import Profile


class CustomerRegisterForm(forms.ModelForm):

    password = forms.CharField(
        widget=forms.PasswordInput
    )

    confirm_password = forms.CharField(
        widget=forms.PasswordInput
    )

    class Meta:
        model = User
        fields = ['username', 'email']

    def clean(self):
        cleaned_data = super().clean()

        if cleaned_data.get('password') != cleaned_data.get('confirm_password'):
            raise forms.ValidationError("Passwords do not match.")

        return cleaned_data

    
def save(self, commit=True):
    user = super().save(commit=False)
    user.set_password(self.cleaned_data['password'])

    user.is_staff = False
    user.is_superuser = False

    if commit:
        user.save()

        Profile.objects.create(
            user=user,
            role='customer',
            status='approved'
        )

    return user



class SellerRegisterForm(forms.ModelForm):

    password = forms.CharField(
        widget=forms.PasswordInput
    )

    confirm_password = forms.CharField(
        widget=forms.PasswordInput
    )

    shop_name = forms.CharField(max_length=150)
    phone = forms.CharField(max_length=15)

    class Meta:
        model = User
        fields = ['username', 'email']

    def clean(self):
        cleaned_data = super().clean()

        if cleaned_data.get('password') != cleaned_data.get('confirm_password'):
            raise forms.ValidationError("Passwords do not match.")

        return cleaned_data

    
def save(self, commit=True):
    user = super().save(commit=False)
    user.set_password(self.cleaned_data['password'])

    user.is_staff = False
    user.is_superuser = False

    if commit:
        user.save()

        Profile.objects.create(
            user=user,
            role='seller',
            status='pending',
            shop_name=self.cleaned_data['shop_name'],
            phone=self.cleaned_data['phone']
        )

    return user



class LoginForm(AuthenticationForm):
    pass
