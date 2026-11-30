from importlib import import_module

from django.apps import apps
from django.test import TestCase

from judge.languages import JAVA_RUN_COMMAND, JAVA_RUN_COMMAND_LEGACY, languages
from options.models import SysOptions

migracion = import_module("options.migrations.0006_java_avisos_a_stderr")


def java(value):
    return next(item for item in value if item["name"] == "Java")["config"]["run"]["command"]


class JavaRunCommandTest(TestCase):
    def guardar(self, comando):
        value = [{"name": "Java", "config": {"run": {"command": comando}}},
                 {"name": "C", "config": {"run": {"command": "/bin/c"}}}]
        SysOptions.objects.update_or_create(key="languages", defaults={"value": value})

    def test_default_sends_jvm_warnings_to_stderr(self):
        comando = java(languages)
        self.assertEqual(comando, JAVA_RUN_COMMAND)
        self.assertIn("-Xlog:disable -Xlog:all=warning:stderr", comando)
        self.assertIn("-XX:+UseSerialGC", comando)
        self.assertEqual(migracion.NUEVO, JAVA_RUN_COMMAND)
        self.assertEqual(migracion.ANTERIOR, JAVA_RUN_COMMAND_LEGACY)

    def test_migration_updates_only_the_legacy_command(self):
        self.guardar(JAVA_RUN_COMMAND_LEGACY)
        migracion.adelante(apps, None)
        value = SysOptions.objects.get(key="languages").value
        self.assertEqual(java(value), JAVA_RUN_COMMAND)
        self.assertEqual(value[1]["config"]["run"]["command"], "/bin/c")
        migracion.atras(apps, None)
        self.assertEqual(java(SysOptions.objects.get(key="languages").value), JAVA_RUN_COMMAND_LEGACY)

    def test_migration_keeps_custom_command(self):
        self.guardar("/usr/bin/java -Xmx64m Main")
        migracion.adelante(apps, None)
        self.assertEqual(java(SysOptions.objects.get(key="languages").value), "/usr/bin/java -Xmx64m Main")
