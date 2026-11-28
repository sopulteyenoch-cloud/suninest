# SuniNest (Django) — Sunyani Rental Marketplace

Full rewrite of the original PHP MVP in **Django**.

## What you get

- Property owners & agents register and submit listings (big simple forms)
- Admin review panel — approve → listing goes live **and auto-posts to social**
- Improved social auto-poster:
  - Facebook Page photo post (Graph API)
  - Instagram Business (container + publish)
  - Generic webhook (Make.com / n8n / Zapier) for X, TikTok, WhatsApp Channel, Telegram…
  - Full post logs in Django admin
- Search & filter by Sunyani areas, type, price
- Featured (ad-like) listings at the top — Paystack / MoMo ready
- Direct WhatsApp chat buttons
- Large, clear UI + soft animations — designed for users who are not highly technical
- PWA-ready manifest

## Quick start (local)

```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env              # edit keys if you have them
python manage.py migrate
python manage.py createsuperuser  # make yourself staff/admin
python manage.py runserver
```

Open http://127.0.0.1:8000

- Public site: `/`
- Register / Login: `/accounts/register/` `/accounts/login/`
- Owner dashboard: `/dashboard/`
- Admin review panel: `/admin-panel/` (staff only)
- Django full admin: `/django-admin/`

## Social auto-post setup

1. Create a Facebook Page + get long-lived Page Access Token and Page ID.
2. Link Instagram Business account if you want IG posts.
3. (Optional) Create a Make.com / n8n scenario that receives a webhook and posts to X / TikTok / WhatsApp Channel.
4. Put the values in `.env`:

```
AUTO_POST_SOCIAL=True
FB_PAGE_ID=...
FB_PAGE_ACCESS_TOKEN=...
IG_BUSINESS_ID=...
SOCIAL_WEBHOOK_URL=https://hook.make.com/...
```

When you click **Approve + Post** in the admin panel, the system posts automatically and logs results.

## Free Python hosting (InfinityFree does **not** support Python)

### Option A — Render (recommended for first live version)
1. Push this project to GitHub.
2. Go to https://render.com → New → Web Service → connect repo.
3. Build: `pip install -r requirements.txt`
4. Start: `gunicorn config.wsgi:application`
5. Add environment variables from `.env.example`.
6. Free tier sleeps after ~15 min idle (first request after sleep is slow).

### Option B — PythonAnywhere
1. Create free account at https://www.pythonanywhere.com
2. Upload code or clone from Git.
3. Create Web App → Manual config → WSGI file pointing to `config.wsgi`.
4. Free tier: one web app, limited outbound internet, no custom domain.

### Option C — Railway
1. https://railway.app → New Project → Deploy from GitHub.
2. Add Postgres plugin if you want.
3. Set start command: `gunicorn config.wsgi:application`
4. Small free monthly credit.

After deploy set `DEBUG=False`, `APP_URL=https://your-domain`, and real Paystack + social keys.

## Demo payments
If `PAYSTACK_SECRET_KEY` is empty, the “Boost” feature runs in **demo mode** (instantly features the listing). Add real keys for live MoMo / card payments.

## Project structure

```
config/          # Django settings & root URLs
accounts/        # Custom User (owner / agent / referrer)
listings/        # Properties, search, dashboard, admin panel
payments/        # Paystack featured listings
social/          # Auto-poster + SocialPostLog
templates/       # Simple big-button templates
static/          # CSS animations + JS
```

Made for Sunyani, Bono Region 🇬🇭
