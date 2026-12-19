from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.conf import settings
from django.utils.crypto import constant_time_compare

from .models import Cohort


class MemberRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    display_name = forms.CharField(max_length=120, required=True)
    class_invite_code = forms.CharField(
        max_length=128, strip=True, label="Class invite code",
        widget=forms.PasswordInput(render_value=False),
        help_text="Ask the RN Collective owner for the current class code.",
    )

    class Meta(UserCreationForm.Meta):
        model = get_user_model()
        fields = ("username", "email", "display_name", "class_invite_code", "password1", "password2")

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if get_user_model().objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "An account already uses this email address. Sign in or use password recovery instead."
            )
        return email

    def clean_class_invite_code(self):
        supplied = self.cleaned_data["class_invite_code"]
        expected = getattr(settings, "RN_CLASS_INVITE_CODE", "")
        if not expected or not constant_time_compare(supplied, expected):
            raise forms.ValidationError("That class invite code is not valid. Please check with the site owner.")
        if Cohort.objects.filter(is_active=True).count() != 1:
            raise forms.ValidationError("Class enrollment is closed until the owner configures exactly one active cohort.")
        return supplied

    def save(self, commit=True):
        user = super().save(commit=False)
        cohort = Cohort.objects.get(is_active=True)
        user.email = self.cleaned_data["email"]
        user.display_name = self.cleaned_data["display_name"]
        user.cohort = cohort
        if commit:
            user.save()
            self.save_m2m()
        return user
