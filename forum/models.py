from django.contrib.auth.models import User
from django.db import models
from django.urls import reverse
from django.utils.timezone import localtime
from django.utils.text import slugify

# Mots remplacés par des étoiles quand un message est envoyé
BANNED_WORDS = ['connard', 'connasse', 'pute', 'salope', 'fdp']


class Category(models.Model):
    """Une catégorie regroupe plusieurs salons (ex : « Leonida & Vice City »)."""
    name = models.CharField('nom', max_length=80)
    description = models.CharField('description', max_length=200, blank=True)
    position = models.IntegerField('ordre', default=0)

    class Meta:
        ordering = ['position']

    def __str__(self):
        return self.name


class Room(models.Model):
    """Un salon de discussion (une page de chat)."""
    name = models.CharField('nom du salon', max_length=60, unique=True)
    slug = models.SlugField(unique=True, editable=False)  # dans l'adresse : /salon/vice-city/
    description = models.CharField('description', max_length=200, blank=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='rooms',
                                 verbose_name='catégorie')
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    is_locked = models.BooleanField('verrouillé', default=False)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        # « Vice City » devient « vice-city »
        self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('forum:room', args=[self.slug])


class Message(models.Model):
    """Un message posté dans un salon."""
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='messages')
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='messages')
    content = models.TextField(max_length=1000)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return self.author.username + ' : ' + self.content[:40]

    @staticmethod
    def censor(text):
        """Remplace chaque mot interdit par des étoiles."""
        words = text.split(' ')
        for i in range(len(words)):
            if words[i].lower() in BANNED_WORDS:
                words[i] = '*' * len(words[i])
        return ' '.join(words)

    def to_dict(self, user):
        """Le message sous forme de dictionnaire, envoyé en JSON au JavaScript."""
        profile = self.author.profile
        can_delete = user.is_authenticated and (user == self.author or user.profile.is_moderator())
        return {
            'id': self.id,
            'author': self.author.username,
            'author_url': reverse('accounts:profile', args=[self.author.username]),
            'avatar': profile.avatar.url if profile.avatar else '',
            'initials': profile.initials(),
            'role': profile.role(),
            'content': self.content,
            'time': localtime(self.created_at).strftime('%d/%m %H:%M'),
            'date': self.created_at.isoformat(),  # date complète, utilisée pour trier en JavaScript
            'can_delete': can_delete,
            'is_mine': user == self.author,
        }


class Report(models.Model):
    """Un signalement : un membre signale un message aux modérateurs."""
    message = models.ForeignKey(Message, on_delete=models.CASCADE, related_name='reports')
    reporter = models.ForeignKey(User, on_delete=models.CASCADE)
    reason = models.CharField('raison', max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return 'Signalement de ' + self.reporter.username


class Trailer(models.Model):
    """Une vidéo YouTube officielle de Rockstar."""
    title = models.CharField('titre', max_length=120)
    youtube_id = models.CharField('identifiant YouTube', max_length=20,
                                  help_text='Les 11 caractères après « watch?v= » dans le lien.')
    description = models.CharField('description', max_length=300, blank=True)
    position = models.IntegerField('ordre', default=0)

    class Meta:
        ordering = ['position']

    def __str__(self):
        return self.title

    def embed_url(self):
        """Adresse du lecteur YouTube à mettre dans une balise <iframe>."""
        return 'https://www.youtube-nocookie.com/embed/' + self.youtube_id

    def watch_url(self):
        return 'https://www.youtube.com/watch?v=' + self.youtube_id
