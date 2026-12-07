"""Asigna la dificultad del banco de práctica según el prefijo del ID.

Los problemas BAS-* y ALT-* se importaron sin campo ni etiqueta de dificultad y quedaron en
«Media». Solo se cambian los que siguen en «Media» (un ajuste manual se respeta). Revertir la
migración no restaura valores: los niveles nuevos son los correctos.
"""
from django.db import migrations


def asignar(apps, schema_editor):
    Problem = apps.get_model("problem", "Problem")
    for prefix, level in (("BAS-", "Low"), ("ALT-", "High")):
        Problem.objects.filter(_id__startswith=prefix, difficulty="Mid").update(difficulty=level)


class Migration(migrations.Migration):
    dependencies = [
        ("problem", "0017_unifica_json"),
    ]
    operations = [
        migrations.RunPython(asignar, migrations.RunPython.noop),
    ]
