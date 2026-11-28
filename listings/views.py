from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator
from django.views.decorators.http import require_POST
from .models import Property, Enquiry
from .forms import PropertyForm, EnquiryForm, SearchForm
from social.poster import syndicate_property


def home(request):
    form = SearchForm(request.GET or None)
    qs = Property.objects.filter(status='approved')

    if form.is_valid():
        q = form.cleaned_data.get('q')
        area = form.cleaned_data.get('area')
        ptype = form.cleaned_data.get('type')
        min_p = form.cleaned_data.get('min_price')
        max_p = form.cleaned_data.get('max_price')
        if q:
            qs = qs.filter(
                Q(title__icontains=q) | Q(description__icontains=q) |
                Q(landmark__icontains=q) | Q(area__icontains=q)
            )
        if area:
            qs = qs.filter(area=area)
        if ptype:
            qs = qs.filter(type=ptype)
        if min_p is not None:
            qs = qs.filter(rent_amount__gte=min_p)
        if max_p is not None:
            qs = qs.filter(rent_amount__lte=max_p)

    featured = qs.filter(is_featured=True)[:6]
    paginator = Paginator(qs, 12)
    page = paginator.get_page(request.GET.get('page'))

    return render(request, 'listings/home.html', {
        'form': form,
        'page_obj': page,
        'featured': featured,
        'total': qs.count(),
    })


def property_detail(request, slug):
    prop = get_object_or_404(Property, slug=slug, status='approved')
    # Increment views
    Property.objects.filter(pk=prop.pk).update(views=prop.views + 1)
    prop.refresh_from_db()

    enquiry_form = EnquiryForm()
    if request.method == 'POST':
        enquiry_form = EnquiryForm(request.POST)
        if enquiry_form.is_valid():
            enq = enquiry_form.save(commit=False)
            enq.property = prop
            enq.save()
            messages.success(request, 'Your message was sent! The owner will contact you.')
            return redirect(prop.get_absolute_url())

    return render(request, 'listings/property_detail.html', {
        'prop': prop,
        'enquiry_form': enquiry_form,
    })


@login_required
def dashboard(request):
    props = Property.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'listings/dashboard.html', {'props': props})


@login_required
def submit_property(request):
    if request.method == 'POST':
        form = PropertyForm(request.POST, request.FILES)
        if form.is_valid():
            prop = form.save(commit=False)
            prop.user = request.user
            prop.status = 'pending'
            prop.save()
            messages.success(
                request,
                'Property submitted! Admin will review it soon. You will see it after approval.'
            )
            return redirect('listings:dashboard')
    else:
        form = PropertyForm()
    return render(request, 'listings/submit.html', {'form': form})


def how_it_works(request):
    return render(request, 'listings/how_it_works.html')


def partner(request):
    return render(request, 'listings/partner.html')


def privacy(request):
    return render(request, 'listings/privacy.html')


def terms(request):
    return render(request, 'listings/terms.html')


# Simple staff admin panel for approving listings
@login_required
def admin_panel(request):
    if not request.user.is_staff:
        messages.error(request, 'Access denied.')
        return redirect('listings:home')
    pending = Property.objects.filter(status='pending').order_by('-created_at')
    recent = Property.objects.exclude(status='pending').order_by('-updated_at')[:20]
    return render(request, 'admin_panel/dashboard.html', {
        'pending': pending,
        'recent': recent,
    })


@login_required
@require_POST
def admin_approve(request, pk):
    if not request.user.is_staff:
        messages.error(request, 'Access denied.')
        return redirect('listings:home')
    prop = get_object_or_404(Property, pk=pk)
    action = request.POST.get('action')
    if action == 'approve':
        prop.status = 'approved'
        prop.is_verified_listing = True
        prop.save()
        # Social auto-post
        results = syndicate_property(prop)
        messages.success(request, f'Approved and social post results: {results}')
    elif action == 'reject':
        prop.status = 'rejected'
        prop.save()
        messages.info(request, 'Listing rejected.')
    elif action == 'feature':
        from django.utils import timezone
        from datetime import timedelta
        prop.is_featured = True
        prop.featured_until = timezone.now() + timedelta(days=7)
        prop.save()
        messages.success(request, 'Marked as featured for 7 days.')
    return redirect('listings:admin_panel')
