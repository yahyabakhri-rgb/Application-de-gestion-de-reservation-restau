from django.db import migrations


def copy_existing_declarations(apps, schema_editor):
    Student = apps.get_model("accounts", "Etudiant")
    Declaration = apps.get_model("accounts", "DeclarationAllergie")
    for student in Student.objects.all().iterator():
        selected = list(student.allergies.values_list("pk", flat=True))
        if selected or student.consentement_allergies:
            declaration, _ = Declaration.objects.get_or_create(
                etudiant_id=student.pk,
                defaults={
                    "consentement": student.consentement_allergies,
                    "date_consentement": student.consentement_date,
                },
            )
            declaration.allergenes.set(selected)


class Migration(migrations.Migration):
    dependencies = [
        ("accounts", "0003_declarationallergie_journal"),
        ("meals", "0002_plat_categorie_reservation_ticket_reservation"),
    ]
    operations = [migrations.RunPython(copy_existing_declarations, migrations.RunPython.noop)]
