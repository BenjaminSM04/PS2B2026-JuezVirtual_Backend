import re

# El juez compila en /judger/run/<id>/ (o /judger/spj/...): esa ruta no aporta nada al
# estudiante y revela la estructura interna. Se deja solo el nombre del archivo (main.c, Main.java).
JUDGE_PATH_RE = re.compile(r"/judger/(?:run|spj)/[^/\s:'\"]+/")


def clean_judge_paths(text):
    if not isinstance(text, str):
        return text
    return JUDGE_PATH_RE.sub("", text)


def clean_statistic_info(info):
    if isinstance(info, dict) and isinstance(info.get("err_info"), str):
        info = dict(info, err_info=clean_judge_paths(info["err_info"]))
    return info
