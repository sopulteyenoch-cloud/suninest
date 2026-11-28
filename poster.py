"""
Improved social media auto-poster for SuniNest.
Posts to Facebook Page (photo + caption) and optional Instagram,
then fires a webhook (Make.com / n8n) for X, TikTok, WhatsApp Channel, Telegram, etc.
"""
import json
import logging
import requests
from django.conf import settings
from .models import SocialPostLog

logger = logging.getLogger(__name__)


def build_caption(prop) -> str:
    from django.conf import settings as s
    url = f"{s.APP_URL}{prop.get_absolute_url()}"
    join_url = f"{s.APP_URL}/partner/"
    price = f"GH₵{prop.rent_amount:,.0f}/{prop.get_rent_period_display()}"
    type_label = prop.get_type_display()
    area = prop.area
    lm = f" ({prop.landmark})" if prop.landmark else ""

    return (
        f"🏠 NEW RENTAL IN SUNYANI!\n\n"
        f"📌 {prop.title}\n"
        f"📍 Location: {area}{lm}, Sunyani\n"
        f"🏷️ Type: {type_label}\n"
        f"💰 Rent: {price}\n\n"
        f"View full photos & chat the owner/agent on WhatsApp 👇\n"
        f"{url}\n\n"
        f"🔑 Landlord or Agent in Sunyani? List free → {join_url}\n\n"
        f"#Sunyani #SunyaniRentals #UENR #STU #BonoRegion #GhanaRealEstate #SuniNest"
    )


def get_image_url(prop) -> str:
    from django.conf import settings as s
    if prop.image:
        return f"{s.APP_URL}{prop.image.url}"
    return f"{s.APP_URL}/static/img/placeholder.png"


def syndicate_property(prop) -> dict:
    """
    Called when admin approves a listing.
    Returns dict of platform → status.
    """
    results = {}
    if not getattr(settings, 'AUTO_POST_SOCIAL', False):
        SocialPostLog.objects.create(
            property=prop, platform='all', status='disabled', response='AUTO_POST_SOCIAL is off'
        )
        return {'status': 'disabled'}

    caption = build_caption(prop)
    img_url = get_image_url(prop)
    prop_url = f"{settings.APP_URL}{prop.get_absolute_url()}"

    # 1. Facebook Page photo post
    if settings.FB_PAGE_ID and settings.FB_PAGE_ACCESS_TOKEN:
        try:
            endpoint = f"https://graph.facebook.com/v21.0/{settings.FB_PAGE_ID}/photos"
            resp = requests.post(
                endpoint,
                data={
                    'url': img_url,
                    'caption': caption,
                    'access_token': settings.FB_PAGE_ACCESS_TOKEN,
                },
                timeout=20,
            )
            data = resp.json()
            status = 'posted' if data.get('id') else 'failed'
            SocialPostLog.objects.create(
                property=prop, platform='facebook', status=status,
                response=json.dumps(data)[:2000]
            )
            results['facebook'] = status
        except Exception as e:
            logger.exception('Facebook post failed')
            SocialPostLog.objects.create(
                property=prop, platform='facebook', status='failed', response=str(e)[:500]
            )
            results['facebook'] = 'failed'
    else:
        results['facebook'] = 'skipped'

    # 2. Instagram (requires IG Business linked to Page — two-step container)
    if settings.IG_BUSINESS_ID and settings.FB_PAGE_ACCESS_TOKEN:
        try:
            # Create media container
            create_url = f"https://graph.facebook.com/v21.0/{settings.IG_BUSINESS_ID}/media"
            c_resp = requests.post(
                create_url,
                data={
                    'image_url': img_url,
                    'caption': caption,
                    'access_token': settings.FB_PAGE_ACCESS_TOKEN,
                },
                timeout=20,
            )
            c_data = c_resp.json()
            creation_id = c_data.get('id')
            if creation_id:
                pub_url = f"https://graph.facebook.com/v21.0/{settings.IG_BUSINESS_ID}/media_publish"
                p_resp = requests.post(
                    pub_url,
                    data={
                        'creation_id': creation_id,
                        'access_token': settings.FB_PAGE_ACCESS_TOKEN,
                    },
                    timeout=20,
                )
                p_data = p_resp.json()
                status = 'posted' if p_data.get('id') else 'failed'
                SocialPostLog.objects.create(
                    property=prop, platform='instagram', status=status,
                    response=json.dumps(p_data)[:2000]
                )
                results['instagram'] = status
            else:
                SocialPostLog.objects.create(
                    property=prop, platform='instagram', status='failed',
                    response=json.dumps(c_data)[:2000]
                )
                results['instagram'] = 'failed'
        except Exception as e:
            logger.exception('Instagram post failed')
            SocialPostLog.objects.create(
                property=prop, platform='instagram', status='failed', response=str(e)[:500]
            )
            results['instagram'] = 'failed'
    else:
        results['instagram'] = 'skipped'

    # 3. Generic webhook (Make.com / n8n / Zapier) for X, TikTok, WhatsApp Channel, Telegram…
    if settings.SOCIAL_WEBHOOK_URL:
        try:
            payload = {
                'event': 'listing_approved',
                'title': prop.title,
                'caption': caption,
                'url': prop_url,
                'image_url': img_url,
                'area': prop.area,
                'type': prop.get_type_display(),
                'price': str(prop.rent_amount),
                'period': prop.rent_period,
                'whatsapp': prop.whatsapp or prop.phone,
            }
            resp = requests.post(settings.SOCIAL_WEBHOOK_URL, json=payload, timeout=15)
            status = 'posted' if resp.ok else 'failed'
            SocialPostLog.objects.create(
                property=prop, platform='webhook', status=status,
                response=f"{resp.status_code}: {resp.text[:500]}"
            )
            results['webhook'] = status
        except Exception as e:
            logger.exception('Webhook failed')
            SocialPostLog.objects.create(
                property=prop, platform='webhook', status='failed', response=str(e)[:500]
            )
            results['webhook'] = 'failed'
    else:
        results['webhook'] = 'skipped'

    return results
