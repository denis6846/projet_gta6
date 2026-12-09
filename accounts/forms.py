from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Profile


class SignUpForm(UserCreationForm):
    """Formulaire d'inscription de Django, avec l'e-mail en plus."""
    email = forms.EmailField(label='Adresse e-mail')

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ('avatar', 'bio', 'favorite_character', 'platform')

    def clean_avatar(self):
        """Vérifie que la photo est une image de moins de 2 Mo."""
        avatar = self.cleaned_data.get('avatar')
        if avatar and hasattr(avatar, 'content_type'):  # un nouveau fichier a été envoyé
            if not avatar.name.lower().endswith(('.jpg', '.jpeg', '.png', '.gif')):
                raise forms.ValidationError('Formats acceptés : JPG, PNG, GIF.')
            if avatar.size > 2 * 1024 * 1024:
                raise forms.ValidationError('Image trop lourde (2 Mo maximum).')
        return avatar
