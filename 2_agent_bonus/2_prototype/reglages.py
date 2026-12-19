"""Tout ce qui se règle dans la pipeline du bonus. Modifier ici, rien ailleurs."""
import os

# --- Clé OpenRouter ------------------------------------------------------------------
# Un fichier texte HORS du repo, qui contient seulement la clé (sk-or-...).
# Le chemin est versionné, la clé non. Si OPENROUTER_API_KEY existe dans l'environnement,
# elle passe en priorité.
# Par défaut : cle_open_router.txt dans le dossier qui CONTIENT le repo (donc hors du repo).
_HORS_REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
CHEMIN_CLE = os.path.join(_HORS_REPO, "cle_open_router.txt")

# --- Modèles (identifiants OpenRouter) -----------------------------------------------
# Même modèle que la campagne de Thibault (benchmark/_tools/run_llm.py).
MODELE_RESOLVEUR = "deepseek/deepseek-v4.1-flash-1017"  # le LLM qui résout le problème
MODELE_AGENT = "deepseek/deepseek-v4.1-flash-1017"      # l'agent correctif
MODELE_JUGE = "deepseek/deepseek-v4.1-flash-1017"       # le juge avant / après (un Claude d'OpenRouter marche aussi)

# Effort de raisonnement envoyé à OpenRouter ("low", "medium", "high" ou None = défaut du
# modèle). Le résolveur reste au défaut (protocole du benchmark). L'agent et le juge n'ont
# pas besoin de 30 000 tokens de raisonnement : c'est l'essentiel du coût.
EFFORT_AGENT = "low"
EFFORT_JUGE = "low"

# --- Budget --------------------------------------------------------------------------
# Chaque appel est noté dans journal_couts.csv. Le coût est compté en « équivalent Haiku »
# (hypothèse prudente : 1 $ / M tokens en entrée, 5 $ / M en sortie), à côté du coût réel
# renvoyé par OpenRouter. Au-delà de BUDGET_USD, llm.appeler refuse d'appeler.
# Coût réel facturé par OpenRouter (colonne cout_reel). 0,10 $ dépensés avant la campagne du 18/12
# (problèmes adverses), qui dispose de 1 $ : plafond total 1,10 $.
BUDGET_USD = 1.10
PRIX_ENTREE_PAR_M = 1.0
PRIX_SORTIE_PAR_M = 5.0
JOURNAL_COUTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "journal_couts.csv")

# --- Instructions (texte brut, modifiables à la main) --------------------------------
DOSSIER_AGENT = os.path.dirname(os.path.abspath(__file__))
INSTRUCTIONS_AGENT = os.path.join(DOSSIER_AGENT, "instructions", "agent_correctif.md")
INSTRUCTIONS_JUGE = os.path.join(DOSSIER_AGENT, "instructions", "juge.md")

# --- Exécution du code rendu par le LLM ----------------------------------------------
DELAI_EXECUTION_S = 120   # au-delà, le code est arrêté et compté comme « ne tourne pas »
DELAI_API_S = 600         # lecture max d'une réponse OpenRouter (les réponses DeepSeek sont longues)

# --- Contrôles -----------------------------------------------------------------------
# Noms des contrôles à désactiver sans toucher au code (voir controles.py).
CONTROLES_DESACTIVES = []

# Écart relatif toléré entre la valeur annoncée et la valeur imprimée par le code (E10).
TOLERANCE_E10 = 0.01

# Si le feedback de l'agent contient ce texte, la boucle s'arrête (rien à corriger).
# Doit rester identique à celui écrit dans instructions/agent_correctif.md.
MARQUEUR_RIEN_A_CORRIGER = "RIEN A CORRIGER"

# --- Jugement automatique ------------------------------------------------------------
# Écart de regret en dessous duquel deux réponses sont jugées équivalentes.
SEUIL_REGRET = 0.001
UTILISER_JUGE_LLM = True  # False : jugement sur les métriques seules, sans appel
