"""Actualiza el comando de ejecución de Java guardado en la base solo si es el original."""
from django.db import migrations

ANTERIOR = "/usr/bin/java -cp {exe_dir} -XX:MaxRAM={max_memory}k Main"
NUEVO = ("/usr/bin/java -cp {exe_dir} -XX:MaxRAM={max_memory}k -XX:+UseSerialGC "
         "-Xlog:disable -Xlog:all=warning:stderr Main")


def cambiar(apps, desde, hacia):
    SysOptions = apps.get_model("options", "SysOptions")
    registro = SysOptions.objects.filter(key="languages").first()
    if registro is None or not isinstance(registro.value, list):
        return
    cambiado = False
    for item in registro.value:
        run = item.get("config", {}).get("run", {}) if item.get("name") == "Java" else {}
        if run.get("command") == desde:  # una configuración personalizada no se toca
            run["command"] = hacia
            cambiado = True
    if cambiado:
        registro.save(update_fields=["value"])


def adelante(apps, schema_editor):
    cambiar(apps, ANTERIOR, NUEVO)


def atras(apps, schema_editor):
    cambiar(apps, NUEVO, ANTERIOR)


class Migration(migrations.Migration):
    dependencies = [("options", "0005_unifica_json")]
    operations = [migrations.RunPython(adelante, atras)]
