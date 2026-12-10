from django.urls import path

from . import views_api

urlpatterns = [
    path("parcelles", views_api.cataleg),
    path("parcelles/<int:parcella_id>/regs", views_api.registrar_reg),
]
