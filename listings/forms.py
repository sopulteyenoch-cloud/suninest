from django import forms
from .models import Property, Enquiry, SUNYANI_AREAS, PROPERTY_TYPES


class PropertyForm(forms.ModelForm):
    class Meta:
        model = Property
        fields = [
            'title', 'type', 'area', 'landmark', 'description',
            'rent_amount', 'rent_period', 'bedrooms', 'bathrooms',
            'phone', 'whatsapp', 'image',
        ]
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control big',
                'placeholder': 'e.g. Nice single room near UENR',
            }),
            'type': forms.Select(attrs={'class': 'form-control big'}),
            'area': forms.Select(attrs={'class': 'form-control big'}, choices=[('', 'Select area')] + [(a, a) for a in SUNYANI_AREAS]),
            'landmark': forms.TextInput(attrs={
                'class': 'form-control big',
                'placeholder': 'Near market, school, etc. (optional)',
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Describe the room/house. Keep it simple.',
            }),
            'rent_amount': forms.NumberInput(attrs={
                'class': 'form-control big',
                'placeholder': 'Amount in GH₵',
                'min': 1,
            }),
            'rent_period': forms.Select(attrs={'class': 'form-control big'}),
            'bedrooms': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'bathrooms': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'phone': forms.TextInput(attrs={
                'class': 'form-control big',
                'placeholder': 'Your phone number',
            }),
            'whatsapp': forms.TextInput(attrs={
                'class': 'form-control big',
                'placeholder': 'WhatsApp number (if different)',
            }),
            'image': forms.ClearableFileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['area'].choices = [('', 'Select Sunyani area')] + [(a, a) for a in SUNYANI_AREAS]
        self.fields['type'].choices = [('', 'Select type')] + list(PROPERTY_TYPES)


class EnquiryForm(forms.ModelForm):
    class Meta:
        model = Enquiry
        fields = ['name', 'phone', 'message']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control big', 'placeholder': 'Your name'}),
            'phone': forms.TextInput(attrs={'class': 'form-control big', 'placeholder': 'Your phone'}),
            'message': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 3,
                'placeholder': 'I am interested… (optional)',
            }),
        }


class SearchForm(forms.Form):
    q = forms.CharField(required=False, widget=forms.TextInput(attrs={
        'class': 'form-control big',
        'placeholder': 'Search street, landmark, keyword…',
    }))
    area = forms.ChoiceField(
        required=False,
        choices=[('', 'All areas')] + [(a, a) for a in SUNYANI_AREAS],
        widget=forms.Select(attrs={'class': 'form-control big'}),
    )
    type = forms.ChoiceField(
        required=False,
        choices=[('', 'All types')] + list(PROPERTY_TYPES),
        widget=forms.Select(attrs={'class': 'form-control big'}),
    )
    min_price = forms.DecimalField(required=False, min_value=0, widget=forms.NumberInput(attrs={
        'class': 'form-control', 'placeholder': 'Min GH₵',
    }))
    max_price = forms.DecimalField(required=False, min_value=0, widget=forms.NumberInput(attrs={
        'class': 'form-control', 'placeholder': 'Max GH₵',
    }))
