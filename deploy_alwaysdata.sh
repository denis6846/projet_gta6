#!/bin/bash
# Déploiement de Vice City Hub sur Alwaysdata (repris du script du TD9).
# A lancer depuis le dossier projet_gta6 : bash deploy_alwaysdata.sh
#
# Dans l'interface Alwaysdata (Web > Sites), configurer le site :
#   - Type : Python WSGI
#   - Chemin de l'application : /projet_gta6/gta6_project/wsgi.py
#   - Répertoire de travail : /projet_gta6
#   - Environnement virtuel : /djangoenv
#   - Chemins statiques : /static/=projet_gta6/static
set -e
HOTE="temel@ssh-temel.alwaysdata.net"
OPTS="-o ControlMaster=auto -o ControlPath=/tmp/gta6-%r@%h -o ControlPersist=600"

cd "$(dirname "$0")"

echo "=== Connexion SSH (mot de passe Alwaysdata) ==="
ssh $OPTS "$HOTE" "mkdir -p projet_gta6"

echo "=== Copie du code (sans la base locale ni les photos) ==="
tar --exclude='.venv' --exclude='__pycache__' --exclude='db.sqlite3' \
    --exclude='media' --exclude='static' --exclude='.DS_Store' -czf /tmp/projet_gta6.tgz .
scp $OPTS /tmp/projet_gta6.tgz "$HOTE":
ssh $OPTS "$HOTE" bash -s <<'DISTANT'
set -e
cd ~/projet_gta6 && tar -xzf ~/projet_gta6.tgz && rm ~/projet_gta6.tgz
[ -d ~/djangoenv ] || python -m venv ~/djangoenv
source ~/djangoenv/bin/activate
pip install -q -r requirements.txt
python manage.py migrate
python manage.py peupler
python manage.py collectstatic --noinput
echo "Pense à créer l'admin une fois : python manage.py createsuperuser"
DISTANT

ssh $OPTS -O exit "$HOTE" 2>/dev/null || true
echo "=== TERMINE : http://temel.alwaysdata.net/ ==="
