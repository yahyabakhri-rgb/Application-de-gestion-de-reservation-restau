from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Etudiant

@admin.register(Etudiant)
class EtudiantAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("Informations EMI", {"fields": ("telephone", "solde", "role", "allergies", "consentement_allergies", "consentement_date", "bloque_jusqua")}),)
    list_display = ("username", "email", "role", "solde", "is_active")
    search_fields = ("username", "email")
