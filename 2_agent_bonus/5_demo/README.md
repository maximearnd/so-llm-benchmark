# Demo (Streamlit)

Site de démonstration de l'agent correcteur, en anglais, pour le palier +5. Il a cinq pages :

| Page | Contenu | Appels API |
|---|---|---|
| Overview | la boucle, les chiffres clés lus dans les campagnes | non |
| Replay a case | 6 cas enregistrés, tour par tour, avec un mode pas à pas | non |
| Try it live | la boucle sur un problème de la banque, un problème durci ou un énoncé collé ; injection de faute en option | oui |
| Results | chaque campagne de `vitrine.json` : tableau, graphique, verdicts appariés | non |
| How it works | les contrôles reliés à la taxonomie, l'étanchéité, les limites, la consigne de l'agent | non |

## Lancer en local

```
pip install -r 2_agent_bonus/5_demo/requirements.txt
streamlit run 2_agent_bonus/5_demo/app.py
```

La clé est lue comme dans la version finale : variable `OPENROUTER_API_KEY`, sinon le fichier hors du repo (`config.CHEMIN_CLE`).

## Fichiers

| Fichier | Rôle |
|---|---|
| `app.py` | point d'entrée : navigation, clé tirée des secrets, barre latérale |
| `vues/*.py` | une page par fichier |
| `frise.py` | la frise des tours, partagée par Replay et Live (seul vrai code d'affichage) |
| `style.py` | le schéma de la boucle et les cartes de chiffres (HTML et CSS) |
| `donnees.py` | lecture des cas, des campagnes et des problèmes ; notation d'un essai après la boucle |
| `vitrine.json` | **ce que le site montre** : cas de rejeu (avec leur texte « What to look at ») et campagnes de la page Results |
| `preparer_rejeu.py` | construit `rejeu/*.json` à partir des traces de campagne listées dans `vitrine.json` |
| `rejeu/` | les cas de rejeu, autonomes (énoncé, tours, évaluation) |

## Ajouter un cas ou une campagne

1. Lancer la campagne, par exemple `python campagne.py essai_banque P01 P05 P11 P14 P15 --essais 3`.
2. L'ajouter à `vitrine.json`, dans `campagnes`. Pour un cas parlant, l'ajouter dans `cas`, avec son dossier de trace et son texte.
3. Lancer `python 2_agent_bonus/5_demo/preparer_rejeu.py`. Le site affiche alors les nouveaux éléments, et les chiffres de la page Overview se recalculent.

## Garde-fous du mode direct (`vues/direct.py`)

- 3 essais par session, 2 essais en même temps au plus, 0,50 $ par jour pour tous les visiteurs. Au-delà, seul le rejeu reste disponible.
- Le plafond global de `config.BUDGET_USD` s'applique, sur le journal `resultats/journal_appels.csv`.
- Un énoncé collé fait au plus 8 000 caractères.
- Le code du LLM tourne dans un processus séparé, avec un délai et **sans aucune variable de clé ou de secret** dans son environnement.
- En plus, fixer une limite de dépense sur la clé dans le compte OpenRouter.

## Mise en ligne (Streamlit Community Cloud)

1. Sur share.streamlit.io, se connecter avec GitHub et choisir « Create app ».
2. Repo `maximearnd/so-llm-benchmark`, branche `bonus_agent_max`, fichier `2_agent_bonus/5_demo/app.py`, Python 3.12.
3. Dans « Advanced settings », puis « Secrets », écrire une seule ligne : `OPENROUTER_API_KEY = "..."`. La clé ne va jamais dans un fichier du repo.
4. Les dépendances sont lues dans `requirements.txt`, à côté de `app.py`.

Le thème (`.streamlit/config.toml`) est lu quand l'app est lancée depuis ce dossier. Si Streamlit Cloud ne le prend pas, le site reste lisible : le style principal est dans `style.py`.
