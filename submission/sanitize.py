import re

# El juez compila en /judger/run/<id>/ (o /judger/spj/...): esa ruta no aporta nada al
# estudiante y revela la estructura interna. Se deja solo el nombre del archivo (main.c, Main.java).
JUDGE_PATH_RE = re.compile(r"/judger/(?:run|spj)/[^/\s:'\"]+/")
# Rutas de la instalación de Go (/usr/lib/go-1.22/src/...) y la caché de compilación del juez.
GO_PATH_RE = re.compile(r"(?:/usr/(?:local/)?lib/go(?:-[\d.]+)?|/usr/local/go|/root/\.cache/go-build|/tmp/go-build\d*)/[^\s:'\"]*")
KILLED_RE = re.compile(r"signal: killed|\bKilled\b")
KILLED_MESSAGE = ("El compilador se interrumpió por el límite de tiempo o memoria del juez. "
                  "Intenta enviar de nuevo; si se repite, avisa al docente.")


def clean_judge_paths(text):
    if not isinstance(text, str):
        return text
    text = GO_PATH_RE.sub("<go>", JUDGE_PATH_RE.sub("", text))
    if KILLED_RE.search(text):
        # «signal: killed» no dice nada al estudiante: el error no está en su código.
        return KILLED_MESSAGE
    return text


def clean_statistic_info(info):
    if isinstance(info, dict) and isinstance(info.get("err_info"), str):
        info = dict(info, err_info=clean_judge_paths(info["err_info"]))
    return info
