import secrets
from datetime import timedelta
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.hashers import make_password
from django.core.mail import send_mail
from django.shortcuts import redirect, render
from django.utils import timezone
from .models import CodeVerification


def login_view(request):
    if request.method == "POST":
        numero = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        user = authenticate(request, username=numero, password=password)
        if user and (not user.bloque_jusqua or user.bloque_jusqua <= timezone.now()):
            user.tentatives_mdp = 0
            user.save(update_fields=["tentatives_mdp"])
            code = f"{secrets.randbelow(1_000_000):06d}"
            CodeVerification.objects.filter(utilisateur=user, utilise=False).update(utilise=True)
            CodeVerification.objects.create(utilisateur=user, code_hash=make_password(code))
            request.session["verification_user"] = user.pk
            send_mail("Votre code EMI Resto", f"Votre code de vérification est {code}. Il expire dans 5 minutes.", None, [user.email])
            return redirect("verify_code")
        from .models import Etudiant
        candidate = Etudiant.objects.filter(username=numero).first()
        if candidate:
            candidate.tentatives_mdp += 1
            if candidate.tentatives_mdp >= 5:
                candidate.bloque_jusqua = timezone.now() + timedelta(minutes=15)
            candidate.save(update_fields=["tentatives_mdp", "bloque_jusqua"])
        messages.error(request, "Identifiant ou mot de passe invalide.")
    return render(request, "accounts/login.html")


def verify_code(request):
    user_id = request.session.get("verification_user")
    if not user_id: return redirect("login")
    record = CodeVerification.objects.filter(utilisateur_id=user_id, utilise=False).order_by("-cree_le").first()
    if request.method == "POST":
        code = request.POST.get("code", "")
        if record and record.est_valide(code, timezone.now()):
            record.utilise = True; record.save(update_fields=["utilise"])
            from .models import Etudiant
            user = Etudiant.objects.get(pk=user_id)
            user.tentatives_code = 0; user.save(update_fields=["tentatives_code"])
            request.session.pop("verification_user", None)
            login(request, user)
            return redirect("meal_list")
        if record:
            record.utilisateur.tentatives_code += 1
            if record.utilisateur.tentatives_code >= 3:
                record.utilisateur.bloque_jusqua = timezone.now() + timedelta(minutes=15)
                record.utilise = True; record.save(update_fields=["utilise"])
            record.utilisateur.save(update_fields=["tentatives_code", "bloque_jusqua"])
        messages.error(request, "Code invalide ou expiré.")
    return render(request, "accounts/verify.html")


@login_required
def logout_view(request):
    if request.method == "POST": logout(request)
    return redirect("meal_list")


@login_required
def profile(request):
    user = request.user
    if request.method == "POST":
        if not request.POST.get("consentement"):
            messages.error(request, "Le consentement est requis pour enregistrer vos allergies.")
        else:
            user.allergies.set(request.POST.getlist("allergies"))
            user.consentement_allergies = True
            user.consentement_date = timezone.now()
            user.save(update_fields=["consentement_allergies", "consentement_date"])
            messages.success(request, "Vos allergies ont été enregistrées.")
    from meals.models import Allergene
    return render(request, "accounts/profile.html", {"allergenes": Allergene.objects.all()})
