from django import forms

from .models import Room


class RoomForm(forms.ModelForm):
    """Formulaire de création d'un salon."""

    class Meta:
        model = Room
        fields = ('name', 'category', 'description')
