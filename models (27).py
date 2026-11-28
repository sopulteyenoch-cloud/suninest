from django.conf import settings
from django.db import models


class Payment(models.Model):
    PLAN_CHOICES = [
        ('featured_7d', 'Featured 7 Days'),
        ('featured_30d', 'Featured 30 Days'),
    ]
    STATUS_CHOICES = [
        ('initialized', 'Initialized'),
        ('success', 'Success'),
        ('failed', 'Failed'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='payments'
    )
    property = models.ForeignKey(
        'listings.Property', on_delete=models.CASCADE, related_name='payments'
    )
    email = models.EmailField()
    reference = models.CharField(max_length=100, unique=True)
    plan_type = models.CharField(max_length=20, choices=PLAN_CHOICES, default='featured_7d')
    amount = models.PositiveIntegerField()  # in pesewas (GHS * 100)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='initialized')
    paid_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.reference} — {self.status}"
