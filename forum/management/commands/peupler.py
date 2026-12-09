"""Remplit la base avec les catégories et salons de départ.

Utilisation : python manage.py peupler
Crée les catégories, les salons, les trailers, 3 comptes de démo et quelques messages.
"""
from django.contrib.auth.models import Group, User
from django.core.management.base import BaseCommand

from accounts.models import MODERATORS_GROUP
from forum.models import Category, Message, Room, Trailer

CATEGORIES = [
    ('📰', 'Actus & Trailers', 'Les annonces de Rockstar, les trailers et les dates.', [
        ('Trailers', 'Analyse image par image des trailers.'),
        ('Annonces Rockstar', 'Les infos officielles, rien que les infos officielles.'),
    ]),
    ('🌴', 'Leonida & Vice City', "La map, les villes, les plages et les marais de l'État de Leonida.", [
        ('Vice City', 'Ocean Beach, les néons et la vie nocturne.'),
        ('Théories sur la map', 'Où commence la map, où finit-elle ?'),
    ]),
    ('🎭', 'Personnages', 'Lucia, Jason et tous les autres.', [
        ('Lucia & Jason', "Le duo façon Bonnie & Clyde : qui fait quoi dans l'histoire ?"),
    ]),
    ('🎮', 'Gameplay & Online', 'Missions, braquages, voitures, et le futur GTA Online.', [
        ('Braquages', 'Les plans, les équipes, les techniques.'),
        ('GTA Online', 'Ce que vous attendez du nouveau mode en ligne.'),
        ('Voitures & véhicules', 'Le garage de rêve à Vice City.'),
    ]),
    ('☕', 'Hors-sujet', 'Tout ce qui ne parle pas de GTA 6.', [
        ('Le bar du Malibu', 'Discussion libre, dans le respect des autres.'),
    ]),
]

# Vidéos officielles de la chaîne YouTube de Rockstar Games (identifiant YouTube)
TRAILERS = [
    ('Trailer de lancement', 'rz1B4B2yBZY', 'Le trailer officiel de la sortie du jeu.'),
    ('Trailer 2', 'VQRLujxTm3c', 'Jason et Lucia au premier plan, Vice City comme jamais (mai 2025).'),
    ('Trailer 1', 'QdBZY2fkU-0', 'Le tout premier trailer : retour à Vice City (décembre 2023).'),
    ('Out Now', '_yl5ELcmugI', 'La courte vidéo de 30 secondes pour la sortie.'),
]

DEMO_USERS = [
    ('lucia_fan', 'lucia', 'ps5'),
    ('jason_vc', 'jason', 'xbox'),
    ('modo_tommy', 'lucia', 'ps5'),
]

DEMO_MESSAGES = [
    ('Trailers', 'lucia_fan', "Le plan de la plage dans le trailer 1 🔥 j'ai fait pause 10 fois"),
    ('Trailers', 'jason_vc', 'Les reflets dans les flaques sont incroyables 😮'),
    ('Trailers', 'modo_tommy', 'Rappel : pas de leaks non vérifiés dans ce salon 👮'),
    ('Vice City', 'jason_vc', 'Qui a déjà repéré le meilleur spot pour le coucher de soleil ? 🌅'),
    ('Lucia & Jason', 'lucia_fan', "Lucia c'est clairement la cerveau du duo 💅"),
]


class Command(BaseCommand):
    help = 'Remplit la base avec les données de départ du forum GTA 6.'

    def handle(self, *args, **options):
        # Catégories et salons
        for position, (emoji, name, description, rooms) in enumerate(CATEGORIES):
            category, created = Category.objects.get_or_create(
                name=name, defaults={'emoji': emoji, 'description': description, 'position': position})
            for room_name, room_description in rooms:
                Room.objects.get_or_create(
                    name=room_name, defaults={'description': room_description, 'category': category})

        # Trailers
        for position, (title, youtube_id, description) in enumerate(TRAILERS):
            Trailer.objects.get_or_create(
                youtube_id=youtube_id,
                defaults={'title': title, 'description': description, 'position': position})

        # Comptes de démo (modo_tommy est mis dans le groupe des modérateurs)
        moderators, created = Group.objects.get_or_create(name=MODERATORS_GROUP)
        for username, character, platform in DEMO_USERS:
            user, created = User.objects.get_or_create(username=username)
            if created:
                user.set_password('vicecity2026')
                user.save()
                user.profile.favorite_character = character
                user.profile.platform = platform
                user.profile.save()
            if username.startswith('modo'):
                user.groups.add(moderators)

        # Quelques messages pour que les salons ne soient pas vides
        if Message.objects.count() == 0:
            for room_name, username, content in DEMO_MESSAGES:
                Message.objects.create(room=Room.objects.get(name=room_name),
                                       author=User.objects.get(username=username),
                                       content=content)

        print('Base remplie. Comptes de démo : lucia_fan, jason_vc, modo_tommy '
              '(mot de passe : vicecity2026)')
