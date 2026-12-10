import json
from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from rest_framework.authtoken.models import Token

from hort.models import Parcella


class Command(BaseCommand):
    help = "Carrega les parcel·les i crea les credencials locals de la demo."

    def handle(self, *args, **options):
        dades = json.loads(Path("/demo/dades-demo.json").read_text(encoding="utf-8"))
        usuaris = {}
        for compte in dades["usuaris"]:
            nom = compte["nom"]
            usuari, creat = get_user_model().objects.get_or_create(
                username=nom, defaults={"email": compte["email"]}
            )
            if creat:
                usuari.set_unusable_password()
                usuari.save(update_fields=["password"])

            usuaris[nom] = usuari
            Token.objects.filter(user=usuari).delete()
            token = Token.objects.create(user=usuari)
            fitxer = Path("/data") / f"token-{nom}"
            fitxer.touch(mode=0o600)
            fitxer.write_text(token.key, encoding="utf-8")

        for parcella in dades["parcelles"]:
            Parcella.objects.update_or_create(
                id=parcella["id"],
                defaults={"nom": parcella["nom"], "responsable": usuaris[parcella["responsable"]]},
            )
