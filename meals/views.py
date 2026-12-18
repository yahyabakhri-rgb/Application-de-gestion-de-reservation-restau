from datetime import timedelta
from decimal import Decimal
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Prefetch
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from .models import Allergene, Repas, Ticket, est_ferme


def meal_list(request):
    today = timezone.localdate()
    meals = Repas.objects.filter(statut=Repas.Statut.PUBLIE, date__gte=today, date__lte=today + timedelta(days=6)).prefetch_related("plats__allergenes")
    allergenes = set(request.user.allergies.values_list("id", flat=True)) if request.user.is_authenticated else set()
    return render(request, "meals/list.html", {"meals": meals, "allergenes_etudiant": allergenes, "now": timezone.now()})


@login_required
def booking(request):
    if request.method != "POST": return redirect("meal_list")
    ids = request.POST.getlist("repas")
    if not ids:
        messages.error(request, "Sélectionnez au moins un repas."); return redirect("meal_list")
    with transaction.atomic():
        meals = list(Repas.objects.select_for_update().filter(pk__in=ids, statut=Repas.Statut.PUBLIE).prefetch_related("plats__allergenes"))
        if len(meals) != len(set(ids)) or any(est_ferme(meal) for meal in meals):
            messages.error(request, "Un repas sélectionné est fermé ou indisponible."); return redirect("meal_list")
        active = set(Ticket.objects.filter(etudiant=request.user, etat=Ticket.Etat.ACTIF, repas__in=meals).values_list("repas_id", flat=True))
        meals = [meal for meal in meals if meal.pk not in active]
        risky = [meal for meal in meals if set(meal.plats.values_list("allergenes__id", flat=True)) & set(request.user.allergies.values_list("id", flat=True))]
        if risky and request.POST.get("confirmer_allergie") != "oui":
            messages.error(request, "Attention : un ou plusieurs repas contiennent un allergène déclaré. Confirmez explicitement pour continuer."); return redirect("meal_list")
        total = sum((meal.prix for meal in meals), Decimal("0.00"))
        user = request.user.__class__.objects.select_for_update().get(pk=request.user.pk)
        if user.solde < total:
            messages.error(request, f"Solde insuffisant : il manque {total - user.solde:.2f} Dhs."); return redirect("meal_list")
        user.solde -= total; user.save(update_fields=["solde"])
        Ticket.objects.bulk_create([Ticket(etudiant=user, repas=meal, montant=meal.prix) for meal in meals])
    messages.success(request, f"Réservation confirmée. Total débité : {total:.2f} Dhs.")
    return redirect("tickets")


@login_required
def tickets(request):
    return render(request, "meals/tickets.html", {"tickets": Ticket.objects.filter(etudiant=request.user).select_related("repas")})


@login_required
def cancel_ticket(request, pk):
    if request.method == "POST":
        with transaction.atomic():
            ticket = get_object_or_404(Ticket.objects.select_for_update(), pk=pk, etudiant=request.user)
            if ticket.etat == Ticket.Etat.ACTIF and not est_ferme(ticket.repas):
                user = request.user.__class__.objects.select_for_update().get(pk=request.user.pk)
                user.solde += ticket.montant; user.save(update_fields=["solde"])
                ticket.etat = Ticket.Etat.ANNULE; ticket.save(update_fields=["etat"])
                messages.success(request, "Ticket annulé et montant recrédité.")
            else: messages.error(request, "Ce ticket ne peut plus être annulé.")
    return redirect("tickets")
