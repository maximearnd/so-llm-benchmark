"""Appel OpenRouter, avec journal des coûts et plafond de budget. Bibliothèque standard seule."""
import csv
import json
import os
import threading
import time
import urllib.error
import urllib.request

import config

API = "https://openrouter.ai/api/v1/chat/completions"
_VERROU = threading.Lock()
CHAMPS = ["horodatage", "role", "modele", "tokens_entree", "tokens_sortie", "cout_usd", "duree_s"]


def cle():
    valeur = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if not valeur and os.path.exists(config.CHEMIN_CLE):
        valeur = open(config.CHEMIN_CLE, encoding="utf-8").read().strip()
    if not valeur:
        raise RuntimeError(f"Clé OpenRouter introuvable : définir OPENROUTER_API_KEY ou créer {config.CHEMIN_CLE}")
    return valeur


def depense():
    """Coût réel cumulé, d'après le journal des appels."""
    if not os.path.exists(config.JOURNAL_APPELS):
        return 0.0
    with open(config.JOURNAL_APPELS, encoding="utf-8") as f:
        return sum(float(l["cout_usd"] or 0) for l in csv.DictReader(f))


def _journaliser(role, modele, usage, duree):
    ligne = {"horodatage": time.strftime("%Y-%m-%dT%H:%M:%S"), "role": role, "modele": modele,
             "tokens_entree": usage.get("prompt_tokens"), "tokens_sortie": usage.get("completion_tokens"),
             "cout_usd": usage.get("cost"), "duree_s": duree}
    with _VERROU:
        os.makedirs(os.path.dirname(config.JOURNAL_APPELS), exist_ok=True)
        neuf = not os.path.exists(config.JOURNAL_APPELS)
        with open(config.JOURNAL_APPELS, "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=CHAMPS)
            if neuf:
                w.writeheader()
            w.writerow(ligne)


def appeler(messages, modele, role, effort=None, essais=3):
    """Envoie une conversation, renvoie (texte, usage). Réessaie sur erreur réseau ou serveur,
    et sur réponse vide (le modèle a parfois tout dépensé en raisonnement)."""
    if depense() >= config.BUDGET_USD:
        raise RuntimeError(f"Budget atteint ({depense():.2f} $ >= {config.BUDGET_USD} $, voir config.py).")
    corps = {"model": modele, "messages": messages, "usage": {"include": True}}
    if effort:
        corps["reasoning"] = {"effort": effort}
    requete = dict(url=API, data=json.dumps(corps).encode(), method="POST",
                   headers={"Authorization": f"Bearer {cle()}", "Content-Type": "application/json",
                            "X-Title": "SO mini-challenge - agent correcteur"})
    attente = 4
    for tentative in range(1, essais + 1):
        try:
            t0 = time.time()
            with urllib.request.urlopen(urllib.request.Request(**requete), timeout=config.DELAI_API_S) as r:
                brut = json.loads(r.read().decode())
            usage = brut.get("usage") or {}
            _journaliser(role, brut.get("model", modele), usage, round(time.time() - t0, 1))
            texte = (brut.get("choices") or [{}])[0].get("message", {}).get("content") or ""
            if texte.strip() or tentative == essais:
                return texte, usage
            continue                                   # réponse vide : nouvel essai immédiat
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or tentative == essais:
                raise RuntimeError(f"OpenRouter HTTP {e.code} : {e.read().decode(errors='replace')[:300]}")
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            if tentative == essais:
                raise RuntimeError(f"OpenRouter injoignable : {e}")
        time.sleep(attente)
        attente *= 2
