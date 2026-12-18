"""Lire une réponse de LLM : bloc JSON final, code Python, et exécution isolée du code."""
import ast
import json
import os
import re
import subprocess
import sys
import tempfile
import textwrap
import time

import config


def extraire_json(texte):
    """Dernier bloc ```json, ou à défaut le dernier objet JSON du texte qui a une clé
    "decision". Renvoie (dict ou None, erreur ou None)."""
    blocs = re.findall(r"```json\s*(.*?)```", texte, re.S)
    if blocs:
        try:
            return json.loads(blocs[-1].strip()), None
        except json.JSONDecodeError as e:
            return None, f"bloc json illisible : {e}"
    lecteur = json.JSONDecoder()
    for debut in reversed([m.start() for m in re.finditer(r"\{", texte)]):
        try:
            objet, _ = lecteur.raw_decode(texte[debut:])
        except json.JSONDecodeError:
            continue
        if isinstance(objet, dict) and "decision" in objet:
            return objet, None
    return None, "aucun bloc json dans la réponse"


def extraire_code(texte):
    """Tous les blocs ```python, dédentés (un bloc placé dans une liste markdown porte une
    indentation qui l'empêcherait de parser). Renvoie le code ou None."""
    blocs = re.findall(r"^[ \t]*```(?:python|py)[^\n]*\n(.*?)^[ \t]*```", texte, re.S | re.M)
    return "\n\n# --- bloc suivant ---\n\n".join(textwrap.dedent(b).strip() for b in blocs) if blocs else None


def executer(code):
    """Exécute le code dans un dossier temporaire, interpréteur isolé (-I), avec délai.
    Le code ne voit aucune variable d'environnement de clé ou de secret (la clé OpenRouter en
    ligne). Ce n'est pas un bac à sable complet : un conteneur jetable reste nécessaire en ligne."""
    try:
        ast.parse(code)
    except SyntaxError as e:
        return {"tourne": False, "stdout": "", "stderr": f"SyntaxError ligne {e.lineno} : {e.msg}", "duree_s": 0}
    with tempfile.TemporaryDirectory() as dossier:
        chemin = f"{dossier}/code.py"
        open(chemin, "w", encoding="utf-8").write(code)
        t0 = time.time()
        try:
            env = {k: v for k, v in os.environ.items() if "KEY" not in k.upper() and "SECRET" not in k.upper()}
            p = subprocess.run([sys.executable, "-I", chemin], cwd=dossier, env=env, capture_output=True, text=True,
                               encoding="utf-8", errors="replace", timeout=config.DELAI_EXECUTION_S)
            return {"tourne": p.returncode == 0, "stdout": p.stdout[-20000:], "stderr": p.stderr[-5000:],
                    "duree_s": round(time.time() - t0, 1)}
        except subprocess.TimeoutExpired:
            return {"tourne": False, "stdout": "", "stderr": f"arrêté après {config.DELAI_EXECUTION_S} s",
                    "duree_s": config.DELAI_EXECUTION_S}


def lire(texte):
    """Tout ce que la boucle et les contrôles utilisent d'une réponse."""
    js, erreur = extraire_json(texte)
    code = extraire_code(texte)
    return {"texte": texte, "json": js, "erreur_json": erreur, "code": code,
            "execution": executer(code) if code else None}
