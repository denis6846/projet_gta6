from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone

MODERATORS_GROUP = 'Moderateurs'


class Profile(models.Model):
    CHARACTER_CHOICES = [('lucia', 'Lucia'), ('jason', 'Jason')]
    PLATFORM_CHOICES = [('ps5', 'PlayStation 5'), ('xbox', 'Xbox Series X|S')]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    avatar = models.FileField('photo de profil', upload_to='avatars/', blank=True)
    bio = models.CharField(max_length=300, blank=True)
    favorite_character = models.CharField('personnage préféré', max_length=10, choices=CHARACTER_CHOICES, blank=True)
    platform = models.CharField('plateforme', max_length=10, choices=PLATFORM_CHOICES, blank=True)
    # date de fin de la sourdine
    muted_until = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.user.username

    def is_muted(self):
        if self.muted_until is not None and self.muted_until > timezone.now():
            return True
        else:
            return False

    def is_moderator(self):
        return self.user.is_staff or self.user.groups.filter(name=MODERATORS_GROUP).count() > 0

    def role(self):
        if self.user.is_superuser:
            return 'Admin'
        if self.is_moderator():
            return 'Modérateur'
        return 'Membre'

    def initials(self):
        return self.user.username[:2].upper()
