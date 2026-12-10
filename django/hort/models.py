from django.conf import settings
from django.db import models


class Parcella(models.Model):
    nom = models.CharField(max_length=100)
    responsable = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)

    class Meta:
        db_table = "parcelles"


class Reg(models.Model):
    parcella = models.ForeignKey(Parcella, on_delete=models.PROTECT)
    usuari = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    litres = models.PositiveSmallIntegerField()
    creat_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "regs"
