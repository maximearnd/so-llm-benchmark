# Étape 2 : bonus, agent correcteur

Le bonus (+5 points) demande une boucle automatique : le LLM formule, son code tourne, des contrôles SO
vérifient la réponse, un agent renvoie un retour, et le LLM corrige. Il faut ensuite prouver par des
chiffres que cette boucle améliore les réponses.

**Pour reprendre : [`recap_bonus_agent.pdf`](recap_bonus_agent.pdf)** (2 pages : ce qui est fait, les chiffres, les prochaines étapes).

Chaque sous-dossier correspond à une étape du travail,
dans l'ordre où elle a été faite.

| Dossier | Étape | Ce qu'on y trouve |
|---|---|---|
| [`1_cadrage/`](1_cadrage/) | Lire les consignes, planifier | les objectifs et la marche à suivre (PDF), le plan de la démo |
| [`2_prototype/`](2_prototype/README.md) | Mettre au point | première pipeline (notebook), cas testés, expériences exp01 à exp07, journal de bord (`JOURNAL.md`) |
| [`3_problemes_durcis/`](3_problemes_durcis/) | Rendre les tests plus durs | 19 problèmes plus difficiles que la banque (X01 à X19), chacun avec `description.md` et une référence vérifiée |
| [`4_version_finale/`](4_version_finale/README.md) | Version à rendre | la boucle propre, au format des fiches du benchmark (`score.py` les note), les campagnes et leurs résultats |
| [`5_demo/`](5_demo/README.md) | Démo en ligne (+5) | l'app Streamlit : rejeu de cas, essai en direct, résultats, méthode |

## Où en est-on

- **Résolveur** : DeepSeek-flash (même modèle que la campagne du benchmark). Sur les problèmes durcis, il donne 33 réponses justes sur 34.
- **Agent** : il n'a dégradé aucune réponse juste. Sur des fautes de modélisation injectées, il en a fait corriger 5 sur 5, contre 0 sur 5 pour un retour neutre (`4_version_finale/resultats/fautes*`).
- **Reste à faire** :
  - la campagne officielle sur nos 15 cartes (+3) ;
  - le gel de l'agent (tag `agent-v1`) avant de tester la banque d'un autre groupe (+4) ;
  - des problèmes inédits et la mise en ligne de la démo (+5).

## Lancer

```
python 2_agent_bonus/4_version_finale/campagne.py essai X05 X13 --essais 1   # une campagne
streamlit run 2_agent_bonus/5_demo/app.py                                    # la démo
```

La clé OpenRouter est lue dans la variable `OPENROUTER_API_KEY`, ou dans un fichier hors du repo (voir `4_version_finale/config.py`). Elle n'est jamais écrite dans le repo.
