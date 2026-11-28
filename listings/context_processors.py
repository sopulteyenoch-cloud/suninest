from django.conf import settings

def site_settings(request):
    return {
        'APP_NAME': getattr(settings, 'APP_NAME', 'SuniNest'),
        'APP_URL': getattr(settings, 'APP_URL', ''),
        'WHATSAPP_NUMBER': getattr(settings, 'WHATSAPP_NUMBER', ''),
        'CURRENCY': getattr(settings, 'CURRENCY', 'GHS'),
    }
