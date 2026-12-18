# EMI Resto

Prototype MVP de réservation des repas EMI (Django, SQLite, interface responsive).

## Lancement local

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py createsuperuser
python manage.py runserver
```

Ouvrir http://127.0.0.1:8000. L'administration est disponible à `/admin/`.
En développement, les codes de double vérification sont écrits dans la console du serveur.

`seed_demo` ajoute les quatorze allergènes et quelques repas d'exemple, avec les dates calculées au lancement.
# Application-de-gestion-de-reservation-restau
