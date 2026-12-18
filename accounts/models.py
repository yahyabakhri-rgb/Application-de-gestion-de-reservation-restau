from django.contrib.auth.models import AbstractUser
from django.db import models


class Etudiant(AbstractUser):
    class Role(models.TextChoices):
        STUDENT = "student", "Étudiant"
        ADMIN = "admin", "Administrateur"
        SUPERADMIN = "superadmin", "Super-administrateur"

    username = models.CharField("numéro étudiant", max_length=32, unique=True)
    email = models.EmailField("e-mail EMI", unique=True)
    telephone = models.CharField(max_length=24, blank=True)
    solde = models.DecimalField(max_digits=9, decimal_places=2, default=0)
    role = models.CharField(max_length=16, choices=Role.choices, default=Role.STUDENT)
    allergies = models.ManyToManyField("meals.Allergene", blank=True, related_name="etudiants")
    consentement_allergies = models.BooleanField(default=False)
    consentement_date = models.DateTimeField(null=True, blank=True)
    tentatives_mdp = models.PositiveSmallIntegerField(default=0)
    tentatives_code = models.PositiveSmallIntegerField(default=0)
    bloque_jusqua = models.DateTimeField(null=True, blank=True)

    USERNAME_FIELD = "username"
    REQUIRED_FIELDS = ["email"]

    def __str__(self):
        return self.username


class CodeVerification(models.Model):
    utilisateur = models.ForeignKey(Etudiant, on_delete=models.CASCADE, related_name="codes")
    code_hash = models.CharField(max_length=128)
    cree_le = models.DateTimeField(auto_now_add=True)
    utilise = models.BooleanField(default=False)

    @property
    def expire_le(self):
        from datetime import timedelta
        return self.cree_le + timedelta(minutes=5)

    def est_valide(self, code, maintenant):
        from datetime import timedelta
        from django.contrib.auth.hashers import check_password
        return not self.utilise and maintenant <= self.cree_le + timedelta(minutes=5) and check_password(code, self.code_hash)


class DeclarationAllergie(models.Model):
    """Consentement et allergies déclarées par un étudiant, selon le diagramme UML."""
    etudiant = models.OneToOneField(Etudiant, on_delete=models.CASCADE, related_name="declaration_allergie")
    allergenes = models.ManyToManyField("meals.Allergene", blank=True, related_name="declarations")
    precision = models.CharField(max_length=160, blank=True)
    consentement = models.BooleanField(default=False)
    date_consentement = models.DateTimeField(null=True, blank=True)
    modifie_le = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Déclaration d'allergies — {self.etudiant.username}"


class Journal(models.Model):
    utilisateur = models.ForeignKey(Etudiant, on_delete=models.SET_NULL, null=True, blank=True, related_name="journal_activites")
    action = models.CharField(max_length=100)
    details = models.JSONField(default=dict, blank=True)
    date = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date"]

    def __str__(self):
        return f"{self.date:%Y-%m-%d %H:%M} — {self.action}"
