# Rapport — Vice City Hub (forum / chat GTA 6)

**Groupe :** NOM1, NOM2, NOM3 — ENSISA IR 1A
**Adresse du serveur :** http://temel.alwaysdata.net/
**Technologies :** Django (serveur), JavaScript + jQuery (client), HTML et CSS écrits à la main (mise en page)

> Brouillon à compléter : remplacer « Qui : ... » et ajouter une capture d'écran (du site, pas du code) sous chaque fonctionnalité.

---

## 1. Inscription et connexion
**Qui :** ...
**Capture :** page d'inscription
On utilise le système de comptes de Django : `UserCreationForm` pour l'inscription (avec l'e-mail en plus), `LoginView` et `LogoutView` pour la connexion. Après l'inscription, le membre est connecté directement et arrive sur la page de son profil.
**Difficulté / solution :** chaque compte doit avoir un profil. Un « signal » Django (`post_save`) crée le profil automatiquement à chaque création de compte, même pour l'admin créé avec `createsuperuser`.

## 2. Plusieurs salons de discussion, création de salon
**Qui :** ...
**Capture :** page d'accueil avec les catégories
Modèles `Category` → `Room` → `Message` (une catégorie a plusieurs salons, un salon a plusieurs messages). Un membre connecté peut créer un salon avec un formulaire (`RoomForm`). L'adresse du salon est fabriquée à partir de son nom avec `slugify` : « Vice City » → `/salon/vice-city/`. La commande `python manage.py peupler` crée les salons de départ.

## 3. Chat en direct (rafraîchissement de la fenêtre)
**Qui :** ...
**Capture :** un salon avec des messages
Dans `chat.js`, la fonction `chargerMessages()` est appelée toutes les 2 secondes avec `setInterval`. Elle demande au serveur les 50 derniers messages avec `$.getJSON` ; la vue Django `api_messages` répond en JSON. Si la liste a changé, on la redessine. L'envoi se fait avec `$.post`, sans recharger la page.
**Difficultés :**
- ne pas faire sauter la liste vers le bas quand quelqu'un lit d'anciens messages → on ne descend que si on était déjà en bas ;
- un message qui contient du HTML ne doit pas s'exécuter → on l'affiche avec `.text()` de jQuery ;
- Django refuse les POST sans jeton CSRF → on envoie `csrfmiddlewaretoken` avec chaque requête.
**Limite :** une requête part toutes les 2 secondes même s'il n'y a rien de nouveau. Les WebSockets seraient plus efficaces mais demandent une librairie interdite par le sujet.

## 4. Gestion des droits (membre / modérateur / admin)
**Qui :** ...
Trois niveaux : membre, modérateur (groupe Django « Moderateurs ») et administrateur (`is_superuser`). La fonction `is_moderator(user)` de `views.py` est vérifiée au début de chaque vue de modération. Seul l'admin peut nommer ou retirer un modérateur, et personne ne peut sanctionner l'admin. L'admin a aussi accès à l'interface `/admin/` de Django.
Toutes les vérifications sont faites côté serveur (Python), car le JavaScript peut être modifié par l'utilisateur dans son navigateur.

## 5. Modération
**Qui :** ...
**Capture :** l'espace modération
- Un membre peut signaler un message (bouton « Signaler ») ; les modérateurs voient les signalements et suppriment le message ou ignorent le signalement.
- L'auteur d'un message ou un modérateur peut le supprimer.
- Sourdine d'1 heure (le membre peut lire mais pas écrire), bannissement (le compte est désactivé et ne peut plus se connecter), et l'inverse.
- Verrouillage d'un salon : plus personne ne peut y écrire, sauf les modérateurs.
- Filtre de mots interdits : ils sont remplacés par des étoiles avant l'enregistrement.

## 6. Mode jour / nuit
**Qui :** ...
**Capture :** la même page dans les deux modes
Le bouton « Mode nuit » du menu appelle la fonction `changerTheme()` de `main.js`. Elle ajoute la classe `nuit` à la balise `<body>` (ou l'enlève), et le CSS a des règles `.nuit` qui changent les couleurs du fond et du texte. Le choix est enregistré dans le `localStorage` du navigateur pour s'en souvenir à la prochaine visite.

## 7. Trailers officiels (vidéos YouTube)
**Qui :** ...
**Capture :** la page Trailers
La page `/trailers/` affiche les vidéos officielles de la chaîne YouTube de Rockstar (Trailer 1, Trailer 2, trailer de lancement, « Out Now ») dans des balises `<iframe>`. Le premier trailer est aussi affiché sur la page d'accueil, avec un lien vers le salon Trailers pour en discuter.
Les vidéos sont stockées dans le modèle `Trailer` (titre, identifiant YouTube, description) : l'admin peut en ajouter une dans `/admin/` sans toucher au code.

## 8. Profils utilisateurs et photos de profil
**Qui :** ...
**Capture :** une page de profil
Chaque membre a une page publique : rôle, bio, personnage préféré, plateforme, nombre de messages. La photo est envoyée par un formulaire avec `enctype="multipart/form-data"` et vérifiée côté serveur (format et 2 Mo maximum). Sans photo, on affiche les 2 premières lettres du pseudo.
**Choix :** `FileField` plutôt qu'`ImageField`, car `ImageField` a besoin de la librairie Pillow, interdite par le sujet.
