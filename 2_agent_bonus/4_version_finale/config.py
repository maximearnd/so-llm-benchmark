"""Réglages de l'agent correcteur. C'est le seul fichier à modifier pour changer de modèle,
de nombre de tours, de délai ou de budget."""
import os

ICI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(ICI))
BENCHMARK = os.path.join(REPO, "1_benchmark")                          # étape 1 : les 15 cartes
PROBLEMES = os.path.join(REPO, "2_agent_bonus", "3_problemes_durcis")  # nos problèmes durcis X01-X19

# --- Clé OpenRouter ----------------------------------------------------------------------
# La variable d'environnement OPENROUTER_API_KEY passe en priorité ; sinon, un fichier texte
# HORS du repo qui contient seulement la clé (par défaut : à côté du dossier du repo).
CHEMIN_CLE = os.path.join(os.path.dirname(REPO), "cle_open_router.txt")

# --- Modèles -------------------------------------------------------------------------------
# NOM_LLM est le nom écrit dans les fiches, comme dans 1_benchmark/_tools/run_llm.py.
NOM_LLM = "DeepSeek-flash"
MODELE_RESOLVEUR = "deepseek/deepseek-v4.1-flash-1017"   # le LLM testé
MODELE_CORRECTEUR = "deepseek/deepseek-v4.1-flash-1017"  # l'agent qui relit et rédige le retour
MODELE_NOTATION = "deepseek/deepseek-v4.1-flash-1017"    # correspondance des noms de décision
EFFORT_CORRECTEUR = "low"   # raisonnement de l'agent : "low" suffit et divise le coût par 5
EFFORT_NOTATION = "low"     # le résolveur reste au défaut du modèle (protocole du benchmark)

# --- Boucle --------------------------------------------------------------------------------
MAX_CORRECTIONS = 2                    # tours de correction au plus, après le premier tour
MARQUEUR_RIEN = "RIEN A CORRIGER"      # réponse de l'agent quand il n'a rien à signaler
INSTRUCTIONS_CORRECTEUR = os.path.join(ICI, "instructions", "correcteur.md")
RETOUR_NEUTRE = ("Please check your answer carefully against the problem statement. If anything is wrong, "
                 "give a corrected model, corrected code and the same final JSON block as before.")
FAUTES = os.path.join(ICI, "fautes.json")   # erreurs de modélisation connues, à injecter (campagne --faute, démo)

# --- Exécution du code rendu ---------------------------------------------------------------
DELAI_EXECUTION_S = 120
DELAI_API_S = 600
TOLERANCE_E10 = 0.01                   # écart relatif toléré entre valeur annoncée et imprimée

# --- Notation (après coup, jamais pendant la boucle) ---------------------------------------
SEUIL_REGRET = 0.001                   # regret au-dessous duquel une décision est juste
COMPLEMENTS_NOTATION = os.path.join(ICI, "complements_notation.json")
CACHE_CORRESPONDANCES = os.path.join(ICI, "cache_correspondances.json")

# --- Sorties et budget ---------------------------------------------------------------------
RESULTATS = os.path.join(ICI, "resultats")
JOURNAL_APPELS = os.path.join(RESULTATS, "journal_appels.csv")
BUDGET_USD = 1.00                      # coût réel cumulé (journal_appels.csv) au-delà duquel on s'arrête
