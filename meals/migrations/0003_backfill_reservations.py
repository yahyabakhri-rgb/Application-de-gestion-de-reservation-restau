from django.db import migrations


def attach_legacy_tickets(apps, schema_editor):
    Ticket = apps.get_model("meals", "Ticket")
    Reservation = apps.get_model("meals", "Reservation")
    for ticket in Ticket.objects.filter(reservation__isnull=True).iterator():
        reservation = Reservation.objects.create(
            etudiant_id=ticket.etudiant_id,
            creee_le=ticket.cree_le,
            total=ticket.montant,
            etat="cancelled" if ticket.etat == "cancelled" else "confirmed",
        )
        Ticket.objects.filter(pk=ticket.pk).update(reservation_id=reservation.pk)


class Migration(migrations.Migration):
    dependencies = [("meals", "0002_plat_categorie_reservation_ticket_reservation")]
    operations = [migrations.RunPython(attach_legacy_tickets, migrations.RunPython.noop)]
