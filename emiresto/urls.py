"""
URL configuration for emiresto project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path
from accounts import views as account_views
from meals import views as meal_views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", meal_views.meal_list, name="meal_list"),
    path("connexion/", account_views.login_view, name="login"),
    path("verification/", account_views.verify_code, name="verify_code"),
    path("deconnexion/", account_views.logout_view, name="logout"),
    path("profil/", account_views.profile, name="profile"),
    path("reservation/", meal_views.booking, name="booking"),
    path("tickets/", meal_views.tickets, name="tickets"),
    path("tickets/<int:pk>/annuler/", meal_views.cancel_ticket, name="cancel_ticket"),
]
