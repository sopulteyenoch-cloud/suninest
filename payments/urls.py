from django.urls import path
from . import views

app_name = 'payments'

urlpatterns = [
    path('feature/<int:pk>/', views.feature_listing, name='feature'),
    path('verify/', views.verify, name='verify'),
    path('webhook/', views.webhook, name='webhook'),
]
