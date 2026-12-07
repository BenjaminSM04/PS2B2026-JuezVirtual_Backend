"""Une la etiqueta «Dificultad: Fácil» con «Dificultad: Baja».

Había dos etiquetas para el mismo nivel y el filtro mostraba ambas. Los problemas con «Fácil»
pasan a «Baja» (y a dificultad baja si seguían en «Media»); luego se borra la etiqueta sobrante.
Revertir no la recrea: la etiqueta unificada es la correcta.
"""
from django.db import migrations

FACIL = "Dificultad: Fácil"
BAJA = "Dificultad: Baja"


def unificar(apps, schema_editor):
    ProblemTag = apps.get_model("problem", "ProblemTag")
    Problem = apps.get_model("problem", "Problem")
    facil = ProblemTag.objects.filter(name=FACIL).first()
    if facil is None:
        return
    baja, _ = ProblemTag.objects.get_or_create(name=BAJA)
    for problem in Problem.objects.filter(tags=facil):
        problem.tags.remove(facil)
        problem.tags.add(baja)
        if problem.difficulty == "Mid":
            problem.difficulty = "Low"
            problem.save(update_fields=["difficulty"])
    facil.delete()


class Migration(migrations.Migration):
    dependencies = [
        ("problem", "0018_dificultad_por_prefijo"),
    ]
    operations = [
        migrations.RunPython(unificar, migrations.RunPython.noop),
    ]
