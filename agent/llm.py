"""Un seul appel OpenRouter. La clé est lue dans un fichier local, jamais dans le repo."""
import json
import os
import time
import urllib.error
import urllib.request

import reglages

API = "https://openrouter.ai/api/v1/chat/completions"


def cle():
    k = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if not k and os.path.exists(reglages.CHEMIN_CLE):
        k = open(reglages.CHEMIN_CLE, encoding="utf-8").read().strip()
    if not k:
        raise RuntimeError(
            f"Pas de clé OpenRouter. Crée le fichier {reglages.CHEMIN_CLE} "
            "avec seulement la clé dedans (sk-or-...), ou change CHEMIN_CLE dans reglages.py.")
    return k


def appeler(messages, modele, essais=3):
    """messages : liste de {"role": "user"|"assistant"|"system", "content": str}.
    Renvoie (texte de la réponse, réponse brute de l'API)."""
    charge = json.dumps({"model": modele, "messages": messages}).encode()
    entetes = {"Authorization": f"Bearer {cle()}", "Content-Type": "application/json",
               "X-Title": "SO mini-challenge - bonus agent"}
    attente = 4
    for tentative in range(1, essais + 1):
        try:
            req = urllib.request.Request(API, data=charge, headers=entetes, method="POST")
            with urllib.request.urlopen(req, timeout=reglages.DELAI_API_S) as r:
                brut = json.loads(r.read().decode())
            texte = (brut.get("choices") or [{}])[0].get("message", {}).get("content") or ""
            return texte, brut
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or tentative == essais:
                raise RuntimeError(f"OpenRouter HTTP {e.code} : {e.read().decode(errors='replace')[:300]}")
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            if tentative == essais:
                raise RuntimeError(f"OpenRouter injoignable : {e}")
        time.sleep(attente)
        attente *= 2
