from django.contrib import admin
from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('reference', 'property', 'plan_type', 'amount', 'status', 'paid_at', 'created_at')
    list_filter = ('status', 'plan_type')
    search_fields = ('reference', 'email')
