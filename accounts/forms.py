import re

from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import CustomUser, StudentProfile


class CustomUserCreationForm(UserCreationForm):
    institutional_id = forms.CharField(
        max_length=50,
        required=True,
        label="Institutional ID",
        help_text="Format: XX-XXXX-XXX",
    )

    class Meta(UserCreationForm.Meta):
        model = CustomUser
        fields = (
            "username",
            "email",
            "first_name",
            "last_name",
            "course",
            "institutional_id",
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            field.widget.attrs.update({
                "class": "form-control"
            })

    def clean_institutional_id(self):
        institutional_id = self.cleaned_data["institutional_id"].strip()

        if not re.fullmatch(r"\d{2}-\d{4}-\d{3}", institutional_id):
            raise forms.ValidationError(
                "Enter a valid Institutional ID in the format XX-XXXX-XXX."
            )

        if StudentProfile.objects.filter(
            institutional_id=institutional_id
        ).exists():
            raise forms.ValidationError(
                "This Institutional ID is already registered."
            )

        return institutional_id

    def save(self, commit=True):
        user = super().save(commit=commit)

        if commit:
            StudentProfile.objects.create(
                user=user,
                institutional_id=self.cleaned_data["institutional_id"],
            )

        return user
