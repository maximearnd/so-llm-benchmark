"""Un seul appel OpenRouter. La clé est lue dans un fichier local, jamais dans le repo.
Chaque appel est journalisé dans journal_couts.csv, avec un plafond de dépense."""
import csv
import json
import os
import threading
import time
import urllib.error
import urllib.request

import reglages

API = "https://openrouter.ai/api/v1/chat/completions"
_VERROU = threading.Lock()


def cle():
    k = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if not k and os.path.exists(reglages.CHEMIN_CLE):
        k = open(reglages.CHEMIN_CLE, encoding="utf-8").read().strip()
    if not k:
        raise RuntimeError(
            f"Pas de clé OpenRouter. Crée le fichier {reglages.CHEMIN_CLE} "
            "avec seulement la clé dedans (sk-or-...), ou change CHEMIN_CLE dans reglages.py.")
    return k


def depense():
    """Total réellement dépensé (cout_reel), d'après journal_couts.csv."""
    if not os.path.exists(reglages.JOURNAL_COUTS):
        return 0.0
    with open(reglages.JOURNAL_COUTS, encoding="utf-8") as f:
        return sum(float(l["cout_reel"] or 0) for l in csv.DictReader(f))


def _journaliser(role, modele, usage, duree):
    ent, sor = usage.get("prompt_tokens") or 0, usage.get("completion_tokens") or 0
    ligne = {"horodatage": time.strftime("%Y-%m-%dT%H:%M:%S"), "role": role, "modele": modele,
             "tokens_entree": ent, "tokens_sortie": sor,
             "tokens_raisonnement": (usage.get("completion_tokens_details") or {}).get("reasoning_tokens"),
             "cout_reel": usage.get("cost"),
             "cout_equiv_haiku": round(ent * reglages.PRIX_ENTREE_PAR_M / 1e6
                                       + sor * reglages.PRIX_SORTIE_PAR_M / 1e6, 5),
             "duree_s": duree}
    with _VERROU:
        neuf = not os.path.exists(reglages.JOURNAL_COUTS)
        with open(reglages.JOURNAL_COUTS, "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(ligne))
            if neuf:
                w.writeheader()
            w.writerow(ligne)


def appeler(messages, modele, role="", effort=None, essais=3):
    """messages : liste de {"role": "user"|"assistant"|"system", "content": str}.
    effort : "low" / "medium" / "high" pour limiter le raisonnement, None = défaut du modèle.
    Renvoie (texte de la réponse, réponse brute de l'API)."""
    if depense() >= reglages.BUDGET_USD:
        raise RuntimeError(f"Budget atteint ({depense():.2f} $ réels >= {reglages.BUDGET_USD} $). "
                           "Augmenter BUDGET_USD dans reglages.py pour continuer.")
    corps = {"model": modele, "messages": messages, "usage": {"include": True}}
    if effort:
        corps["reasoning"] = {"effort": effort}
    charge = json.dumps(corps).encode()
    entetes = {"Authorization": f"Bearer {cle()}", "Content-Type": "application/json",
               "X-Title": "SO mini-challenge - bonus agent"}
    attente = 4
    for tentative in range(1, essais + 1):
        try:
            t0 = time.time()
            req = urllib.request.Request(API, data=charge, headers=entetes, method="POST")
            with urllib.request.urlopen(req, timeout=reglages.DELAI_API_S) as r:
                brut = json.loads(r.read().decode())
            _journaliser(role, brut.get("model", modele), brut.get("usage") or {}, round(time.time() - t0, 1))
            choix = (brut.get("choices") or [{}])[0]
            texte = choix.get("message", {}).get("content") or ""
            if texte.strip() or tentative == essais:
                return texte, brut
            # réponse vide : le modèle a tout dépensé en raisonnement (vu sur X10). On réessaie
            # tout de suite, ce n'est pas une surcharge du serveur.
            print(f"[llm] réponse vide ({role}, fin : {choix.get('finish_reason')}), nouvel essai", flush=True)
            continue
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or tentative == essais:
                raise RuntimeError(f"OpenRouter HTTP {e.code} : {e.read().decode(errors='replace')[:300]}")
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            if tentative == essais:
                raise RuntimeError(f"OpenRouter injoignable : {e}")
        time.sleep(attente)
        attente *= 2
