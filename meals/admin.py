from django.contrib import admin
from .models import Allergene, Plat, Repas, Reservation, Ticket

@admin.register(Allergene)
class AllergeneAdmin(admin.ModelAdmin):
    search_fields = ("nom",)

@admin.register(Plat)
class PlatAdmin(admin.ModelAdmin):
    list_display = ("nom", "aucun_allergene")
    filter_horizontal = ("allergenes",)

@admin.register(Repas)
class RepasAdmin(admin.ModelAdmin):
    list_display = ("date", "type", "prix", "statut")
    list_filter = ("date", "type", "statut")
    filter_horizontal = ("plats",)

@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ("etudiant", "repas", "montant", "etat", "cree_le")
    list_filter = ("etat",)

@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ("id", "etudiant", "creee_le", "total", "etat")
    list_filter = ("etat", "creee_le")
