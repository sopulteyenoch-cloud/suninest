from django.contrib import admin
from .models import Property, Enquiry


@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):
    list_display = ('title', 'area', 'type', 'rent_amount', 'status', 'is_featured', 'is_verified_listing', 'views', 'created_at')
    list_filter = ('status', 'type', 'area', 'is_featured', 'is_verified_listing')
    search_fields = ('title', 'description', 'landmark', 'phone')
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ('views', 'created_at', 'updated_at')
    actions = ['approve_and_post', 'mark_featured']

    @admin.action(description='Approve selected & auto-post to social')
    def approve_and_post(self, request, queryset):
        from social.poster import syndicate_property
        for prop in queryset:
            prop.status = 'approved'
            prop.is_verified_listing = True
            prop.save()
            syndicate_property(prop)
        self.message_user(request, f'{queryset.count()} listing(s) approved and social posts triggered.')

    @admin.action(description='Mark as featured (7 days)')
    def mark_featured(self, request, queryset):
        from django.utils import timezone
        from datetime import timedelta
        until = timezone.now() + timedelta(days=7)
        queryset.update(is_featured=True, featured_until=until)
        self.message_user(request, f'{queryset.count()} marked featured.')


@admin.register(Enquiry)
class EnquiryAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone', 'property', 'created_at')
    search_fields = ('name', 'phone', 'message')
