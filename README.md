# Vice City Hub — forum / chat GTA 6

Projet de Programmation Web (ENSISA IR 1A, 2026-2027).
Django côté serveur, JavaScript (jQuery) + Bootstrap côté client. Aucune autre librairie.

## Lancer le projet en local

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python manage.py migrate
python manage.py peupler             # salons, trailers, 3 comptes de démo
python manage.py createsuperuser     # le compte admin
python manage.py runserver
```

Puis ouvrir http://127.0.0.1:8000/

Comptes de démo (mot de passe `vicecity2026`) : `lucia_fan`, `jason_vc`, `modo_tommy` (modérateur).

## Tests

```bash
python manage.py test
```

## Organisation du code

| Dossier | Rôle |
|---|---|
| `gta6_project/` | Configuration Django (settings, urls) |
| `accounts/` | Inscription, connexion, profils, photos de profil |
| `forum/` | Catégories, salons, messages, signalements, modération, trailers, API JSON du chat |
| `forum/static/forum/js/` | `main.js` (mode jour/nuit), `chat.js` (chat en direct), `emoji.js` (émojis), `home.js` (API météo et Wikipédia) |
| `templates/` | Gabarit commun `base.html` |

## Mise en ligne (Alwaysdata)

Voir `deploy_alwaysdata.sh` (même principe que le TD9).
