"""Extraire le bloc JSON et le code d'une réponse, puis exécuter le code à part."""
import ast
import json
import re
import subprocess
import sys
import tempfile
import textwrap
import time

import reglages


def extraire_json(texte):
    """Dernier bloc ```json de la réponse. Renvoie (dict ou None, message d'erreur ou None)."""
    blocs = re.findall(r"```json\s*(.*?)```", texte, re.S)
    if blocs:
        try:
            return json.loads(blocs[-1].strip()), None
        except json.JSONDecodeError as e:
            return None, f"bloc json illisible : {e}"
    # sans balise : le dernier objet JSON du texte qui contient "decision"
    dec = json.JSONDecoder()
    for m in reversed([m.start() for m in re.finditer(r"\{", texte)]):
        try:
            obj, _ = dec.raw_decode(texte[m:])
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict) and "decision" in obj:
            return obj, None
    return None, "aucun bloc json dans la réponse"


def extraire_code(texte):
    """Tous les blocs ```python, chacun débarrassé de l'indentation de la liste markdown
    qui l'entoure (sinon le code ne parse pas). Renvoie le code ou None."""
    blocs = re.findall(r"^([ \t]*)```(?:python|py)[^\n]*\n(.*?)^[ \t]*```", texte, re.S | re.M)
    morceaux = [textwrap.dedent(corps) for _, corps in blocs]
    return "\n\n# --- bloc suivant ---\n\n".join(m.strip() for m in morceaux) if morceaux else None


def code_valide(code):
    try:
        ast.parse(code)
        return True, None
    except SyntaxError as e:
        return False, f"SyntaxError ligne {e.lineno} : {e.msg}"


def executer(code):
    """Lance le code dans un dossier temporaire, avec un délai maximal.
    Renvoie {"tourne", "code_retour", "stdout", "stderr", "duree_s"}."""
    ok, err = code_valide(code)
    if not ok:
        return {"tourne": False, "code_retour": None, "stdout": "", "stderr": err, "duree_s": 0}
    with tempfile.TemporaryDirectory() as d:
        chemin = f"{d}/code.py"
        open(chemin, "w", encoding="utf-8").write(code)
        t0 = time.time()
        try:
            p = subprocess.run([sys.executable, "-I", chemin], cwd=d, capture_output=True,
                               text=True, encoding="utf-8", errors="replace",
                               timeout=reglages.DELAI_EXECUTION_S)
            return {"tourne": p.returncode == 0, "code_retour": p.returncode,
                    "stdout": p.stdout[-20000:], "stderr": p.stderr[-5000:],
                    "duree_s": round(time.time() - t0, 1)}
        except subprocess.TimeoutExpired:
            return {"tourne": False, "code_retour": None, "stdout": "",
                    "stderr": f"arrêté après {reglages.DELAI_EXECUTION_S} s",
                    "duree_s": reglages.DELAI_EXECUTION_S}
