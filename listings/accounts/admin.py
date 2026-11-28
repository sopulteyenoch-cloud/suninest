from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('username', 'email', 'first_name', 'role', 'phone', 'is_verified', 'status', 'is_staff')
    list_filter = ('role', 'status', 'is_verified', 'is_staff')
    fieldsets = BaseUserAdmin.fieldsets + (
        ('SuniNest', {'fields': ('phone', 'role', 'agency_name', 'is_verified', 'status')}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('SuniNest', {'fields': ('phone', 'role', 'agency_name')}),
    )
