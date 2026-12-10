from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]

    operations = [
        migrations.CreateModel(
            name="Parcella",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("nom", models.CharField(max_length=100)),
                ("responsable", models.ForeignKey(on_delete=models.PROTECT, to=settings.AUTH_USER_MODEL)),
            ],
            options={"db_table": "parcelles"},
        ),
        migrations.CreateModel(
            name="Reg",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("litres", models.PositiveSmallIntegerField()),
                ("creat_en", models.DateTimeField(auto_now_add=True)),
                ("parcella", models.ForeignKey(on_delete=models.PROTECT, to="hort.parcella")),
                ("usuari", models.ForeignKey(on_delete=models.PROTECT, to=settings.AUTH_USER_MODEL)),
            ],
            options={"db_table": "regs"},
        ),
    ]
