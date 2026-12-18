from datetime import timedelta
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.utils import timezone
from accounts.models import Etudiant
from meals.models import Allergene, Plat, Repas

ALLERGENES = ["Céréales contenant du gluten", "Crustacés", "Œufs", "Poissons", "Arachides", "Soja", "Lait", "Fruits à coque", "Céleri", "Moutarde", "Graines de sésame", "Anhydride sulfureux et sulfites", "Lupin", "Mollusques"]

class Command(BaseCommand):
    help = "Ajoute les 14 allergènes réglementaires et un menu de démonstration."
    def handle(self, *args, **options):
        allergens = {name: Allergene.objects.get_or_create(nom=name)[0] for name in ALLERGENES}
        sample_dishes = {
            Repas.Type.PETIT_DEJEUNER: ("Pain complet, beurre et yaourt", "Pain, beurre et yaourt nature.", ["Céréales contenant du gluten", "Lait"]),
            Repas.Type.DEJEUNER: ("Assiette végétarienne", "Légumes de saison, riz et salade.", []),
            Repas.Type.DINER: ("Poulet sauce cacahuète", "Poulet accompagné de riz et d’une sauce aux arachides.", ["Arachides", "Soja"]),
        }
        dishes = {}
        for kind, (name, description, allergen_names) in sample_dishes.items():
            dish, _ = Plat.objects.get_or_create(nom=name, defaults={"description": description})
            dish.description = description
            dish.aucun_allergene = not allergen_names
            dish.save(update_fields=["description", "aucun_allergene"])
            dish.allergenes.set([allergens[label] for label in allergen_names])
            dishes[kind] = dish
        dates = [timezone.localdate() + timedelta(days=i) for i in range(1, 5)]
        for day in dates:
            for kind, price in [(Repas.Type.PETIT_DEJEUNER, "0.80"), (Repas.Type.DEJEUNER, "1.40"), (Repas.Type.DINER, "1.40")]:
                meal, created = Repas.objects.get_or_create(type=kind, date=day, defaults={"prix": Decimal(price), "statut": Repas.Statut.PUBLIE})
                meal.statut = Repas.Statut.PUBLIE
                meal.prix = Decimal(price)
                meal.save(update_fields=["statut", "prix"])
                meal.plats.set([dishes[kind]])
        demo_users = [
            ("20260001", "student@emi.local", "DemoPass123!", "Étudiant démonstration", "26.60"),
            ("20260002", "allergie@emi.local", "DemoPass123!", "Étudiant allergique", "26.60"),
        ]
        for username, email, password, label, balance in demo_users:
            user, created = Etudiant.objects.get_or_create(username=username, defaults={"email": email, "first_name": label, "solde": Decimal(balance)})
            if created:
                user.set_password(password)
                user.save(update_fields=["password"])
            if username == "20260002":
                user.allergies.add(allergens["Arachides"])
                user.consentement_allergies = True
                user.consentement_date = timezone.now()
                user.save(update_fields=["consentement_allergies", "consentement_date"])
        self.stdout.write(self.style.SUCCESS("Allergènes, menus et comptes de démonstration prêts."))
        self.stdout.write("Comptes étudiants : 20260001 et 20260002 ; mot de passe : DemoPass123!")
