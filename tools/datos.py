#!/usr/bin/env python3
"""
Datos de la app (v2.5.5+): ya no viven en una línea de index.html sino en data/.

  data/indice.json            orden de las claves de DATA y archivo de cada una
  data/repertorio/<key>.json  una apertura de DATA.REP por archivo
  data/<clave>.json           el resto de los módulos (radar.json, plan.json, ...)

Todos los archivos van indentados (2 espacios, UTF-8, salto de línea final) para que un PR muestre
solo las líneas que cambian. La app los pide con ?v=APP_VERSION y los arma en el orden del índice.

Uso desde otras herramientas:
  from datos import load_data, write_data
  D = load_data("index.html")     # también lee el formato viejo (const DATA = {...} en index.html)
  write_data(D, repo)             # reescribe data/ con el mismo formato (para cambios de contenido)

Línea de comandos:
  python tools/datos.py --check   # rearma DATA desde data/ y confirma que cada archivo tiene el formato estándar
"""
import json, os, re, sys

REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GROUPS = {"REP": "repertorio", "LATER": "mas-adelante"}  # listas de aperturas: un archivo por apertura (LATER salió en la 2.11.0; sigue aquí para leer versiones viejas)


def fmt(obj):
    """Formato estándar de un archivo de datos."""
    return json.dumps(obj, ensure_ascii=False, indent=2) + "\n"


def compact(D):
    """DATA en una sola línea, igual que el viejo `const DATA = ...` de index.html."""
    return json.dumps(D, ensure_ascii=False, separators=(",", ":"))


def _repo_of(path):
    path = os.path.abspath(path)
    return path if os.path.isdir(path) else os.path.dirname(path)


def _inline(html_path):
    with open(html_path, encoding="utf-8") as f:
        for line in f:
            if line.strip().startswith("const DATA = "):
                m = re.match(r"\s*const DATA = (\{.*\});?\s*$", line)
                if m:
                    return json.loads(m.group(1))
    return None


def load_index(repo):
    with open(os.path.join(repo, "data", "indice.json"), encoding="utf-8") as f:
        return json.load(f)


def files_of(idx):
    out = []
    for e in idx:
        out += e["archivos"] if "archivos" in e else [e["archivo"]]
    return out


NEW_KEYS = {"MOMENTOS": "momentos.json", "PARTIDAS": "partidas.json", "AMENAZAS": "amenazas.json", "LINEAS": "lineas.json", "BUENAS": "buenas.json"}  # v2.7.0: módulos que no existían antes


def old_files(repo=REPO_DIR):
    """Archivos de datos anteriores a la 2.7.0 (para comparar con versiones viejas)."""
    return [f for f in files_of(load_index(repo)) if f not in NEW_KEYS.values()]


def load_data(path=REPO_DIR):
    """DATA completo. `path`: index.html o la carpeta del repo. Si no hay data/indice.json, lee el formato viejo."""
    repo = _repo_of(path)
    if os.path.exists(os.path.join(repo, "data", "indice.json")):
        idx = load_index(repo)
        rd = lambda f: json.load(open(os.path.join(repo, "data", f), encoding="utf-8"))
        return {e["clave"]: ([rd(f) for f in e["archivos"]] if "archivos" in e else rd(e["archivo"])) for e in idx}
    D = _inline(os.path.join(repo, "index.html") if os.path.isdir(path) else path)
    if D is None:
        raise ValueError("No encontré data/indice.json ni 'const DATA = {...}' en index.html")
    return D


def layout(D):
    """Índice por defecto: aperturas una por archivo; cada otra clave en <clave>.json."""
    idx = []
    for k, v in D.items():
        if k in GROUPS:
            keys = [o["key"] for o in v]
            assert len(set(keys)) == len(keys), "aperturas con key repetida en " + k
            idx.append({"clave": k, "archivos": ["%s/%s.json" % (GROUPS[k], key) for key in keys]})
        else:
            idx.append({"clave": k, "archivo": k.lower() + ".json"})
    return idx


def write_data(D, repo=REPO_DIR, idx=None):
    """Escribe data/ desde DATA. Conserva el índice existente salvo que cambien las claves o las aperturas."""
    data_dir = os.path.join(repo, "data")
    if idx is None:
        idx = layout(D)
    os.makedirs(data_dir, exist_ok=True)
    written = []
    for e in idx:
        v = D[e["clave"]]
        if "archivos" in e:
            assert len(e["archivos"]) == len(v)
            pairs = zip(e["archivos"], v)
        else:
            pairs = [(e["archivo"], v)]
        for f, obj in pairs:
            p = os.path.join(data_dir, f)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(fmt(obj))
            written.append(f)
    with open(os.path.join(data_dir, "indice.json"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(fmt(idx))
    return ["indice.json"] + written


def check(repo=REPO_DIR):
    """Rearma DATA y revisa que cada archivo esté en formato estándar. Devuelve (DATA, problemas)."""
    problems = []
    idx = load_index(repo)
    for f in ["indice.json"] + files_of(idx):
        raw = open(os.path.join(repo, "data", f), encoding="utf-8").read()
        if raw != fmt(json.loads(raw)):
            problems.append(f + ": formato distinto al estándar (indent 2, UTF-8, salto final)")
    on_disk = set()
    for root, _, fs in os.walk(os.path.join(repo, "data")):
        for x in fs:
            on_disk.add(os.path.relpath(os.path.join(root, x), os.path.join(repo, "data")).replace(os.sep, "/"))
    extra = on_disk - set(["indice.json"] + files_of(idx))
    if extra:
        problems.append("archivos que el índice no usa: " + ", ".join(sorted(extra)))
    return load_data(repo), problems


if __name__ == "__main__":
    if "--check" in sys.argv:
        D, probs = check()
        print("DATA: %d claves, %d bytes en una línea" % (len(D), len(compact(D).encode())))
        for p in probs:
            print("PROBLEMA", p)
        sys.exit(1 if probs else 0)
    print(__doc__)
