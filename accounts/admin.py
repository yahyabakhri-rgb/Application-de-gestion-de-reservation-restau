from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import DeclarationAllergie, Etudiant, Journal

@admin.register(Etudiant)
class EtudiantAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("Informations EMI", {"fields": ("telephone", "solde", "role", "allergies", "consentement_allergies", "consentement_date", "bloque_jusqua")}),)
    list_display = ("username", "email", "role", "solde", "is_active")
    search_fields = ("username", "email")

@admin.register(DeclarationAllergie)
class DeclarationAllergieAdmin(admin.ModelAdmin):
    list_display = ("etudiant", "consentement", "date_consentement", "modifie_le")
    search_fields = ("etudiant__username", "precision")
    filter_horizontal = ("allergenes",)

@admin.register(Journal)
class JournalAdmin(admin.ModelAdmin):
    list_display = ("date", "utilisateur", "action")
    list_filter = ("action",)
    readonly_fields = ("date", "utilisateur", "action", "details")
