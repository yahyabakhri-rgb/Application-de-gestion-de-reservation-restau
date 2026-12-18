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
        plat, _ = Plat.objects.get_or_create(nom="Assiette végétarienne", defaults={"description": "Légumes de saison et accompagnement"})
        plat.aucun_allergene = True
        plat.save()
        dates = [timezone.localdate() + timedelta(days=i) for i in range(1, 5)]
        for day in dates:
            for kind, price in [(Repas.Type.PETIT_DEJEUNER, "0.80"), (Repas.Type.DEJEUNER, "1.40"), (Repas.Type.DINER, "1.40")]:
                meal, created = Repas.objects.get_or_create(type=kind, date=day, defaults={"prix": Decimal(price), "statut": Repas.Statut.PUBLIE})
                if created: meal.plats.add(plat)
        self.stdout.write(self.style.SUCCESS("14 allergènes et menus de démonstration ajoutés."))
