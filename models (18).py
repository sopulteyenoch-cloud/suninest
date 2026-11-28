from django.db import models


class SocialPostLog(models.Model):
    property = models.ForeignKey(
        'listings.Property', on_delete=models.CASCADE, related_name='social_posts'
    )
    platform = models.CharField(max_length=40)  # facebook, instagram, webhook, etc.
    status = models.CharField(max_length=40)    # posted, failed, disabled, skipped
    response = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.platform} → {self.property.title} ({self.status})"
