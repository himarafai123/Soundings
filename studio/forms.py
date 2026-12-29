from django import forms

from .models import Mix


class MixForm(forms.ModelForm):
    class Meta:
        model = Mix
        fields = ["name", "scene", "levels"]
        widgets = {"scene": forms.HiddenInput(), "levels": forms.HiddenInput()}
