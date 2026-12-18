from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo
from django.conf import settings
from django.db import models
from django.utils import timezone


class Allergene(models.Model):
    nom = models.CharField(max_length=60, unique=True)
    def __str__(self): return self.nom


class Plat(models.Model):
    nom = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    allergenes = models.ManyToManyField(Allergene, blank=True, related_name="plats")
    aucun_allergene = models.BooleanField(default=False)
    def __str__(self): return self.nom


class Repas(models.Model):
    class Type(models.TextChoices):
        PETIT_DEJEUNER = "breakfast", "Petit-déjeuner"
        DEJEUNER = "lunch", "Déjeuner"
        DINER = "dinner", "Dîner"
    class Statut(models.TextChoices):
        BROUILLON = "draft", "Brouillon"
        PUBLIE = "published", "Publié"
    type = models.CharField(max_length=12, choices=Type.choices)
    date = models.DateField()
    prix = models.DecimalField(max_digits=6, decimal_places=2)
    plats = models.ManyToManyField(Plat, blank=True, related_name="repas")
    statut = models.CharField(max_length=12, choices=Statut.choices, default=Statut.BROUILLON)
    class Meta:
        ordering = ["date", "type"]
        constraints = [models.UniqueConstraint(fields=["type", "date"], name="unique_type_repas_date")]
    def __str__(self): return f"{self.get_type_display()} — {self.date}"


def est_ferme(repas, maintenant=None):
    maintenant = maintenant or timezone.now()
    local = maintenant.astimezone(ZoneInfo("Africa/Casablanca"))
    limite = datetime.combine(repas.date - timedelta(days=1), time(15), ZoneInfo("Africa/Casablanca"))
    return local >= limite or repas.date < local.date()


class Ticket(models.Model):
    class Etat(models.TextChoices):
        ACTIF = "active", "Actif"
        ANNULE = "cancelled", "Annulé"
        CONSOMME = "consumed", "Consommé"
    etudiant = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="tickets")
    repas = models.ForeignKey(Repas, on_delete=models.PROTECT, related_name="tickets")
    montant = models.DecimalField(max_digits=6, decimal_places=2)
    etat = models.CharField(max_length=12, choices=Etat.choices, default=Etat.ACTIF)
    cree_le = models.DateTimeField(auto_now_add=True)
    class Meta:
        constraints = [models.UniqueConstraint(fields=["etudiant", "repas"], condition=models.Q(etat="active"), name="unique_ticket_actif")]

