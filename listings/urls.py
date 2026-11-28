from django.urls import path
from . import views

app_name = 'listings'

urlpatterns = [
    path('', views.home, name='home'),
    path('property/<slug:slug>/', views.property_detail, name='property_detail'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('submit/', views.submit_property, name='submit'),
    path('how-it-works/', views.how_it_works, name='how_it_works'),
    path('partner/', views.partner, name='partner'),
    path('privacy/', views.privacy, name='privacy'),
    path('terms/', views.terms, name='terms'),
    path('admin-panel/', views.admin_panel, name='admin_panel'),
    path('admin-panel/<int:pk>/action/', views.admin_approve, name='admin_approve'),
]
