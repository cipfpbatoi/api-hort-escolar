from django.urls import path

from . import views_api

urlpatterns = [
    path("login", views_api.login),
    path("logout", views_api.logout),
    path("parcelles", views_api.cataleg),
    path("parcelles/<int:parcella_id>/regs", views_api.registrar_reg),
    path(
        "parcelles/<int:parcella_id>/regs/<int:reg_id>",
        views_api.gestionar_reg,
    ),
]
