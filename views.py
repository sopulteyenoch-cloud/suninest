"""
Paystack integration stubs — wire with real keys in production.
"""
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse, HttpResponse
from django.utils import timezone
from datetime import timedelta
import uuid
import requests

from listings.models import Property
from .models import Payment


@login_required
def feature_listing(request, pk):
    prop = get_object_or_404(Property, pk=pk, user=request.user)
    if request.method == 'POST':
        plan = request.POST.get('plan', 'featured_7d')
        amount_ghs = settings.FEATURED_7D_GHS if plan == 'featured_7d' else settings.FEATURED_30D_GHS
        amount_pesewas = amount_ghs * 100
        reference = f"SN-{uuid.uuid4().hex[:12].upper()}"

        payment = Payment.objects.create(
            user=request.user,
            property=prop,
            email=request.user.email,
            reference=reference,
            plan_type=plan,
            amount=amount_pesewas,
        )

        if not settings.PAYSTACK_SECRET_KEY:
            # Demo mode: mark success immediately
            payment.status = 'success'
            payment.paid_at = timezone.now()
            payment.save()
            days = 7 if plan == 'featured_7d' else 30
            prop.is_featured = True
            prop.featured_until = timezone.now() + timedelta(days=days)
            prop.save()
            messages.success(request, f'Demo: Listing featured for {days} days!')
            return redirect('listings:dashboard')

        # Real Paystack init
        headers = {
            'Authorization': f'Bearer {settings.PAYSTACK_SECRET_KEY}',
            'Content-Type': 'application/json',
        }
        payload = {
            'email': request.user.email,
            'amount': amount_pesewas,
            'currency': 'GHS',
            'reference': reference,
            'callback_url': f"{settings.APP_URL}/payments/verify/",
            'metadata': {'property_id': prop.id, 'plan': plan},
        }
        try:
            resp = requests.post(
                'https://api.paystack.co/transaction/initialize',
                json=payload, headers=headers, timeout=15
            )
            data = resp.json()
            if data.get('status'):
                return redirect(data['data']['authorization_url'])
            messages.error(request, data.get('message', 'Payment init failed'))
        except Exception as e:
            messages.error(request, f'Payment error: {e}')
        return redirect('listings:dashboard')

    return render(request, 'payments/feature.html', {
        'prop': prop,
        'price_7d': settings.FEATURED_7D_GHS,
        'price_30d': settings.FEATURED_30D_GHS,
        'public_key': settings.PAYSTACK_PUBLIC_KEY,
    })


def verify(request):
    reference = request.GET.get('reference') or request.GET.get('trxref')
    if not reference:
        messages.error(request, 'No reference')
        return redirect('listings:dashboard')

    payment = get_object_or_404(Payment, reference=reference)
    if payment.status == 'success':
        messages.info(request, 'Already verified')
        return redirect('listings:dashboard')

    if not settings.PAYSTACK_SECRET_KEY:
        messages.error(request, 'Paystack not configured')
        return redirect('listings:dashboard')

    headers = {'Authorization': f'Bearer {settings.PAYSTACK_SECRET_KEY}'}
    try:
        resp = requests.get(
            f'https://api.paystack.co/transaction/verify/{reference}',
            headers=headers, timeout=15
        )
        data = resp.json()
        if data.get('status') and data['data']['status'] == 'success':
            payment.status = 'success'
            payment.paid_at = timezone.now()
            payment.save()
            prop = payment.property
            days = 7 if payment.plan_type == 'featured_7d' else 30
            prop.is_featured = True
            prop.featured_until = timezone.now() + timedelta(days=days)
            prop.save()
            messages.success(request, f'Payment successful! Listing featured for {days} days.')
        else:
            payment.status = 'failed'
            payment.save()
            messages.error(request, 'Payment verification failed')
    except Exception as e:
        messages.error(request, str(e))
    return redirect('listings:dashboard')


@csrf_exempt
def webhook(request):
    # Basic webhook receiver — verify signature in production
    return HttpResponse('ok')
