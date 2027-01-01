
from django.db import models
from accounts.models import Profile


class Vendor(models.Model):

    profile = models.OneToOneField(
        Profile,
        on_delete=models.CASCADE,
        related_name='vendor'
    )

    shop_description = models.TextField(
        blank=True,
        help_text="Describe your shop and products"
    )

    shop_address = models.TextField(
        blank=True
    )

    website = models.URLField(
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return self.profile.shop_name or self.profile.user.username
