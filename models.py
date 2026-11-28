from django.conf import settings
from django.db import models
from django.utils.text import slugify
from django.utils import timezone
import uuid


SUNYANI_AREAS = [
    'Sunyani Central', 'Abesim', 'Fiapre', 'New Dormaa', 'Nsoatre',
    'Chiraa', 'Odumase', 'Baakoniaba', 'Penkwase', 'Estate',
    'SDA Area', 'UENR Area', 'STU Area', 'Magazine', 'Market Area',
    'Airport Residential', 'Yelogu', 'Kotokrom', 'Dormaa Road',
    'Berekum Road', 'Tech Area', 'Asufufu', 'Other',
]

PROPERTY_TYPES = [
    ('single_room', 'Single Room'),
    ('chamber_hall', 'Chamber and Hall'),
    ('apartment', 'Apartment (2-3 Bed)'),
    ('house', 'Self-contained House'),
    ('shop', 'Shop / Store'),
    ('office', 'Office Space'),
    ('land', 'Land'),
    ('other', 'Other'),
]


class Property(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending Review'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('rented', 'Rented'),
    ]
    PERIOD_CHOICES = [
        ('month', 'Per Month'),
        ('year', 'Per Year'),
        ('day', 'Per Day'),
        ('one_time', 'One-time'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='properties'
    )
    title = models.CharField(max_length=180)
    slug = models.SlugField(max_length=210, unique=True, blank=True)
    type = models.CharField(max_length=30, choices=PROPERTY_TYPES)
    area = models.CharField(max_length=100)
    landmark = models.CharField(max_length=180, blank=True)
    description = models.TextField()
    rent_amount = models.DecimalField(max_digits=12, decimal_places=2)
    rent_period = models.CharField(max_length=20, choices=PERIOD_CHOICES, default='month')
    bedrooms = models.PositiveSmallIntegerField(null=True, blank=True)
    bathrooms = models.PositiveSmallIntegerField(null=True, blank=True)
    phone = models.CharField(max_length=30)
    whatsapp = models.CharField(max_length=30, blank=True)
    image = models.ImageField(upload_to='uploads/', blank=True, null=True)
    gallery = models.JSONField(default=list, blank=True)  # list of image paths
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    is_verified_listing = models.BooleanField(default=False)
    is_featured = models.BooleanField(default=False)
    featured_until = models.DateTimeField(null=True, blank=True)
    views = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-is_featured', '-created_at']
        verbose_name_plural = 'Properties'
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['area']),
            models.Index(fields=['type']),
            models.Index(fields=['rent_amount']),
            models.Index(fields=['is_featured']),
        ]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)[:180] or str(uuid.uuid4())[:8]
            candidate = base
            n = 1
            while Property.objects.filter(slug=candidate).exclude(pk=self.pk).exists():
                candidate = f"{base}-{n}"
                n += 1
            self.slug = candidate
        super().save(*args, **kwargs)

    @property
    def is_currently_featured(self):
        if not self.is_featured:
            return False
        if self.featured_until and self.featured_until < timezone.now():
            return False
        return True

    @property
    def whatsapp_link(self):
        num = (self.whatsapp or self.phone or '').replace('+', '').replace(' ', '')
        if not num.startswith('233') and num.startswith('0'):
            num = '233' + num[1:]
        text = f"Hello, I saw your listing on SuniNest: {self.title}"
        return f"https://wa.me/{num}?text={text}"

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('listings:property_detail', kwargs={'slug': self.slug})


class Enquiry(models.Model):
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='enquiries')
    name = models.CharField(max_length=120)
    phone = models.CharField(max_length=30)
    message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Enquiries'

    def __str__(self):
        return f"{self.name} → {self.property.title}"
