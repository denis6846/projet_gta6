# Point d'entrée utilisé par le serveur web en production (Alwaysdata) pour lancer le site.
import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'gta6_project.settings')

application = get_wsgi_application()
