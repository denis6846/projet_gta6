"""Tests automatiques. Lancement : python manage.py test"""
from datetime import timedelta

from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.utils import timezone

from accounts.models import MODERATORS_GROUP

from .models import Category, Message, Report, Room, Trailer


class ForumTests(TestCase):

    def setUp(self):
        """Exécuté avant chaque test : un salon, deux membres et un modérateur."""
        category = Category.objects.create(name='Leonida')
        self.room = Room.objects.create(name='Vice City', category=category)
        self.lucia = User.objects.create_user('lucia', password='motdepasse-123')
        self.jason = User.objects.create_user('jason', password='motdepasse-123')
        self.modo = User.objects.create_user('modo', password='motdepasse-123')
        self.modo.groups.add(Group.objects.create(name=MODERATORS_GROUP))

    def envoyer(self, texte):
        return self.client.post('/api/salon/vice-city/envoyer/', {'content': texte})

    # ---------- Pages
    def test_pages(self):
        for url in ['/', '/trailers/', '/salon/vice-city/', '/comptes/connexion/']:
            self.assertEqual(self.client.get(url).status_code, 200)

    def test_profil_cree_automatiquement(self):
        self.assertEqual(self.lucia.profile.role(), 'Membre')
        self.assertEqual(self.modo.profile.role(), 'Modérateur')

    def test_inscription(self):
        self.client.post('/comptes/inscription/', {
            'username': 'tommy', 'email': 'tommy@vc.com',
            'password1': 'Vercetti-1986!', 'password2': 'Vercetti-1986!'})
        self.assertTrue(User.objects.filter(username='tommy').exists())

    # ---------- Chat
    def test_envoyer_et_lire(self):
        self.client.force_login(self.lucia)
        self.envoyer('Salut Vice City')
        data = self.client.get('/api/salon/vice-city/messages/').json()
        self.assertEqual(data['messages'][0]['content'], 'Salut Vice City')

    def test_visiteur_ne_peut_pas_ecrire(self):
        self.assertEqual(self.envoyer('Salut').status_code, 401)

    def test_mots_interdits(self):
        self.client.force_login(self.lucia)
        self.envoyer('espèce de connard')
        self.assertEqual(Message.objects.get().content, 'espèce de *******')

    def test_sourdine(self):
        self.lucia.profile.muted_until = timezone.now() + timedelta(minutes=10)
        self.lucia.profile.save()
        self.client.force_login(self.lucia)
        self.assertEqual(self.envoyer('Test').status_code, 403)

    def test_salon_verrouille(self):
        self.room.is_locked = True
        self.room.save()
        self.client.force_login(self.lucia)
        self.assertEqual(self.envoyer('Test').status_code, 403)
        self.client.force_login(self.modo)
        self.assertEqual(self.envoyer('Annonce').status_code, 200)

    # ---------- Modération
    def test_supprimer_message(self):
        message = Message.objects.create(room=self.room, author=self.lucia, content='abc')
        url = '/api/message/' + str(message.id) + '/supprimer/'
        self.client.force_login(self.jason)       # pas l'auteur, pas modo : refusé
        self.assertEqual(self.client.post(url).status_code, 403)
        self.client.force_login(self.modo)        # modo : accepté
        self.client.post(url)
        self.assertEqual(Message.objects.count(), 0)

    def test_signaler(self):
        message = Message.objects.create(room=self.room, author=self.lucia, content='abc')
        self.client.force_login(self.jason)
        self.client.post('/api/message/' + str(message.id) + '/signaler/', {'reason': 'spam'})
        self.assertEqual(Report.objects.count(), 1)

    def test_page_moderation_interdite_aux_membres(self):
        self.client.force_login(self.lucia)
        self.assertRedirects(self.client.get('/moderation/'), '/')

    def test_bannir(self):
        self.client.force_login(self.modo)
        self.client.post('/moderation/membre/' + str(self.lucia.id) + '/', {'action': 'ban'})
        self.lucia.refresh_from_db()
        self.assertFalse(self.lucia.is_active)

    # ---------- Trailers
    def test_trailer(self):
        Trailer.objects.create(title='Trailer 2', youtube_id='VQRLujxTm3c')
        self.assertContains(self.client.get('/trailers/'), 'youtube-nocookie.com/embed/VQRLujxTm3c')
