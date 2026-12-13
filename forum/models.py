from django.contrib.auth.models import User
from django.db import models


class Category(models.Model):
    name = models.CharField('nom', max_length=80)
    description = models.CharField(max_length=200, blank=True)
    position = models.IntegerField(default=0)

    def __str__(self):
        return self.name


class Room(models.Model):
    name = models.CharField('nom du salon', max_length=60, unique=True)
    description = models.CharField(max_length=200, blank=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='rooms', verbose_name='catégorie')
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    is_locked = models.BooleanField(default=False)

    def __str__(self):
        return self.name


class Message(models.Model):
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='messages')
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='messages')
    content = models.TextField(max_length=1000)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.author.username + ' : ' + self.content[:40]


class Report(models.Model):
    message = models.ForeignKey(Message, on_delete=models.CASCADE, related_name='reports')
    reporter = models.ForeignKey(User, on_delete=models.CASCADE)
    reason = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return 'Signalement de ' + self.reporter.username


class Trailer(models.Model):
    title = models.CharField('titre', max_length=120)
    youtube_id = models.CharField(max_length=20)
    description = models.CharField(max_length=300, blank=True)
    position = models.IntegerField(default=0)

    def __str__(self):
        return self.title

    def embed_url(self):
        return 'https://www.youtube-nocookie.com/embed/' + self.youtube_id

    def watch_url(self):
        return 'https://www.youtube.com/watch?v=' + self.youtube_id
