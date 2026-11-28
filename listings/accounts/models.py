from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    ROLE_CHOICES = [
        ('owner', 'Property Owner'),
        ('agent', 'Agent'),
        ('referrer', 'Referrer'),
    ]
    phone = models.CharField(max_length=30, blank=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='owner')
    agency_name = models.CharField(max_length=150, blank=True)
    is_verified = models.BooleanField(default=False)
    status = models.CharField(
        max_length=20,
        choices=[('active', 'Active'), ('suspended', 'Suspended')],
        default='active',
    )

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.role})"
