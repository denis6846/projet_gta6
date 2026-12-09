from django.contrib.auth.models import User
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone

# Nom du groupe Django qui contient les modérateurs
MODERATORS_GROUP = 'Moderateurs'


class Profile(models.Model):
    """Infos en plus du compte Django : photo, bio, et sourdine (modération)."""

    CHARACTER_CHOICES = [
        ('lucia', 'Lucia'),
        ('jason', 'Jason'),
    ]
    PLATFORM_CHOICES = [
        ('ps5', 'PlayStation 5'),
        ('xbox', 'Xbox Series X|S'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    avatar = models.FileField('photo de profil', upload_to='avatars/', blank=True)
    bio = models.CharField('bio', max_length=300, blank=True)
    favorite_character = models.CharField('personnage préféré', max_length=10,
                                          choices=CHARACTER_CHOICES, blank=True)
    platform = models.CharField('plateforme', max_length=10, choices=PLATFORM_CHOICES, blank=True)
    # Un membre en sourdine peut lire mais pas écrire jusqu'à cette date
    muted_until = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.user.username

    def is_muted(self):
        return self.muted_until is not None and self.muted_until > timezone.now()

    def is_moderator(self):
        """Un admin (staff) ou un membre du groupe Moderateurs."""
        return self.user.is_staff or self.user.groups.filter(name=MODERATORS_GROUP).exists()

    def role(self):
        if self.user.is_superuser:
            return 'Admin'
        if self.is_moderator():
            return 'Modérateur'
        return 'Membre'

    def initials(self):
        """Les 2 premières lettres du pseudo, affichées s'il n'y a pas de photo."""
        return self.user.username[:2].upper()


@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    """Dès qu'un compte est créé (inscription ou createsuperuser), on lui crée un profil."""
    if created:
        Profile.objects.create(user=instance)
