
from django import forms

from .models import (
    Product,
    ProductReview,
    ProductOffer,
)


# ==================================================
# PRODUCT FORM
# ==================================================

class ProductForm(forms.ModelForm):

    class Meta:
        model = Product

        fields = [
            'name',
            'description',
            'price',
            'category',
            'image',
            'stock',
        ]

        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter product name'
            }),

            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Enter product description',
                'rows': 4
            }),

            'price': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter price'
            }),

            'category': forms.Select(attrs={
                'class': 'form-control'
            }),

            'image': forms.ClearableFileInput(attrs={
                'class': 'form-control'
            }),

            'stock': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter stock quantity'
            }),
        }


# ==================================================
# PRODUCT REVIEW FORM
# ==================================================

class ProductReviewForm(forms.ModelForm):

    class Meta:
        model = ProductReview

        fields = [
            'rating',
            'comment',
        ]

        widgets = {
            'rating': forms.Select(attrs={
                'class': 'form-control'
            }),

            'comment': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Write your experience about this product...',
                'rows': 4
            }),
        }


# ==================================================
# FLASH SALE FORM
# ==================================================

class FlashSaleForm(forms.ModelForm):

    class Meta:
        model = ProductOffer

        fields = [
            'product',
            'discount_percentage',
            'start_date',
            'end_date',
        ]

        widgets = {
            'product': forms.Select(attrs={
                'class': 'form-control'
            }),

            'discount_percentage': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'max': '100',
                'placeholder': 'Enter discount percentage'
            }),

            'start_date': forms.DateTimeInput(attrs={
                'class': 'form-control',
                'type': 'datetime-local',
                'step': '1'
            }),

            'end_date': forms.DateTimeInput(attrs={
                'class': 'form-control',
                'type': 'datetime-local',
                'step': '1'
            }),
        }

    def __init__(self, *args, user=None, **kwargs):

        super().__init__(*args, **kwargs)

        # Default: no products available.
        self.fields['product'].queryset = Product.objects.none()

        if user is None:
            return

        if not user.is_authenticated or not user.is_active:
            return

        # Admin can select all approved products.
        if user.is_staff or user.is_superuser:

            self.fields['product'].queryset = Product.objects.filter(
                status='approved'
            ).select_related('seller')

        else:

            # Sellers can select only their own approved products.
            profile = getattr(user, 'zivo_profile', None)

            if (
                profile is not None
                and profile.role == 'seller'
                and profile.status == 'approved'
            ):

                self.fields['product'].queryset = Product.objects.filter(
                    seller=user,
                    status='approved'
                )

        # During editing, make sure the existing product
        # remains available only if the user owns it
        # or is an administrator.
        if self.instance and self.instance.pk:

            current_product = self.instance.product

            if user.is_staff or user.is_superuser:

                self.fields['product'].queryset = (
                    self.fields['product'].queryset
                    | Product.objects.filter(
                        pk=current_product.pk,
                        status='approved'
                    )
                )

            elif current_product.seller_id == user.id:

                self.fields['product'].queryset = (
                    self.fields['product'].queryset
                    | Product.objects.filter(
                        pk=current_product.pk,
                        seller=user,
                        status='approved'
                    )
                )

    def clean(self):

        cleaned_data = super().clean()

        product = cleaned_data.get('product')
        start_date = cleaned_data.get('start_date')
        end_date = cleaned_data.get('end_date')
        discount = cleaned_data.get('discount_percentage')

        if product and product.status != 'approved':

            raise forms.ValidationError(
                'Only approved products can have Flash Sales.'
            )

        if start_date and end_date:

            if end_date <= start_date:

                raise forms.ValidationError(
                    'End date must be after start date.'
                )

        if discount is not None:

            if not 1 <= discount <= 100:

                raise forms.ValidationError(
                    'Discount must be between 1 and 100 percent.'
                )

        return cleaned_data
class ProductOfferForm(forms.ModelForm):

    class Meta:
        model = ProductOffer
        fields = [
            'product',
            'discount_percentage',
            'start_date',
            'end_date',
        ]

        widgets = {
            'product': forms.Select(attrs={
                'class': 'form-control'
            }),

            'discount_percentage': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter discount percentage'
            }),

            'start_date': forms.DateTimeInput(attrs={
                'class': 'form-control',
                'type': 'datetime-local'
            }),

            'end_date': forms.DateTimeInput(attrs={
                'class': 'form-control',
                'type': 'datetime-local'
            }),
        }
