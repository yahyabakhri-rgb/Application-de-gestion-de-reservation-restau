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

## Correspondance avec le diagramme UML

Le modèle Django comprend maintenant `Etudiant`, `CodeVerification`, `DeclarationAllergie`, `Journal`, `Repas`, `Plat`, `Allergene`, `Reservation` et `Ticket`. Une réservation regroupe les tickets de plusieurs repas ; les migrations rattachent aussi les anciens tickets. Les déclarations d’allergies conservent le consentement, sa date, les allergènes et une précision libre. Les actions de connexion, déclaration, réservation et annulation sont journalisées. `Repas.est_ferme()` et `Repas.contient_allergene()` portent les règles métier correspondantes.

Django `AbstractUser` fournit l’authentification et le hachage du mot de passe. Pour préserver les comptes déjà créés, les rôles étudiant, administrateur et super-administrateur restent des valeurs de `Etudiant.role` au lieu d’être convertis en tables de sous-classes. La base reste SQLite pour le prototype local, conformément au planning ; l’intégration à une base de production n’est pas configurée.

## Répartition du code

L’interface et ses interactions légères sont dans `templates/`, `static/app.css` et `static/app.js`. Django/Python ne sert que les pages, persiste les données et impose les contrôles qui ne doivent pas être contournés dans le navigateur (connexion, code temporaire, allergies, délai de réservation, solde et tickets).
