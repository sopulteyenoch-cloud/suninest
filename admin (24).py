from django.contrib import admin
from .models import SocialPostLog


@admin.register(SocialPostLog)
class SocialPostLogAdmin(admin.ModelAdmin):
    list_display = ('property', 'platform', 'status', 'created_at')
    list_filter = ('platform', 'status')
    readonly_fields = ('property', 'platform', 'status', 'response', 'created_at')
