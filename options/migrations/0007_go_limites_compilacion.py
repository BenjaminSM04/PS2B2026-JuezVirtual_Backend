"""Copia a la base los límites de compilación de Go del código (30 s de CPU, 60 s reales, 2 GB).

La configuración de lenguajes se guardó en la base con los valores antiguos (3 s / 5 s) y el
juez mataba al compilador de Go (signal 9) con código válido. Solo se cambian los campos que
siguen con el valor antiguo: una configuración personalizada se respeta.
"""
from django.db import migrations

ANTERIOR = {"max_cpu_time": 3000, "max_real_time": 5000, "max_memory": 1024 * 1024 * 1024,
            "compile_command": "/usr/bin/go build -o {exe_path} {src_path}"}
NUEVO = {"max_cpu_time": 30000, "max_real_time": 60000, "max_memory": 2 * 1024 * 1024 * 1024,
         "compile_command": "/usr/bin/go build -p=1 -o {exe_path} {src_path}"}


def cambiar(apps, desde, hacia):
    SysOptions = apps.get_model("options", "SysOptions")
    registro = SysOptions.objects.filter(key="languages").first()
    if registro is None or not isinstance(registro.value, list):
        return
    cambiado = False
    for item in registro.value:
        if item.get("name") != "Golang":
            continue
        compile_ = item.get("config", {}).get("compile", {})
        for campo, valor in desde.items():
            if compile_.get(campo) == valor:
                compile_[campo] = hacia[campo]
                cambiado = True
    if cambiado:
        registro.save(update_fields=["value"])


def adelante(apps, schema_editor):
    cambiar(apps, ANTERIOR, NUEVO)


def atras(apps, schema_editor):
    cambiar(apps, NUEVO, ANTERIOR)


class Migration(migrations.Migration):
    dependencies = [("options", "0006_java_avisos_a_stderr")]
    operations = [migrations.RunPython(adelante, atras)]
