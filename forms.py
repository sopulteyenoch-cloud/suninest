from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User


class RegisterForm(UserCreationForm):
    name = forms.CharField(
        max_length=120,
        widget=forms.TextInput(attrs={'class': 'form-control big', 'placeholder': 'Full name'}),
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-control big', 'placeholder': 'Email'}),
    )
    phone = forms.CharField(
        max_length=30,
        widget=forms.TextInput(attrs={'class': 'form-control big', 'placeholder': 'Phone number'}),
    )
    role = forms.ChoiceField(
        choices=User.ROLE_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control big'}),
    )
    agency_name = forms.CharField(
        required=False, max_length=150,
        widget=forms.TextInput(attrs={'class': 'form-control big', 'placeholder': 'Agency name (agents only)'}),
    )

    class Meta:
        model = User
        fields = ['name', 'email', 'phone', 'role', 'agency_name', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({'class': 'form-control big', 'placeholder': 'Password'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control big', 'placeholder': 'Confirm password'})

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = self.cleaned_data['email']
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['name']
        user.phone = self.cleaned_data['phone']
        user.role = self.cleaned_data['role']
        user.agency_name = self.cleaned_data.get('agency_name', '')
        if commit:
            user.save()
        return user


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control big', 'placeholder': 'Email'}),
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control big', 'placeholder': 'Password'}),
    )
