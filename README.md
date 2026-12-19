# Can LLMs model decisions under uncertainty?

Mini innovation project du cours Stochastic Optimization (ORRA, CS 3A, CentraleSupélec, prof. Yiping Fang).
On construit une banque de 15 problèmes de décision sous incertitude, on les soumet à des LLM, et on note leurs réponses contre nos formulations de référence.

Le brief complet : [docs/brief/SO_mini_challenge_slides_1.pdf](docs/brief/SO_mini_challenge_slides_1.pdf).

## Échéances

| Date | Quoi | Où ça se joue dans le repo |
|---|---|---|
| 20/01/2027 | Gel du protocole : problèmes, prompts, métriques figés | `1_benchmark/` |
| 31/01/2027 | Paquet benchmark (zip, un dossier par problème) | `1_benchmark/_tools/faire_paquet.sh` |
| 28/02/2027 | Rendu final : journal d'expérience + rapport de 10 pages max | `3_rapport/` |

## Où trouver quoi

```
.
├── README.md            ← tu es ici : carte du repo
├── TACHES.md            ← qui fait quoi en ce moment (à mettre à jour avant de commencer)
├── CONTRIBUTING.md      ← comment on travaille avec git sans se marcher dessus
├── CLAUDE.md            ← consignes lues automatiquement par le Claude de chacun
├── requirements.txt     ← dépendances Python (RSOME, numpy, scipy)
│
├── docs/                ← tout ce qui n'est PAS livré mais aide à travailler
│   ├── brief/           ← l'énoncé du prof (PDF)
│   ├── decisions/       ← une fiche par décision de groupe (pourquoi on a tranché X)
│   └── reunions/        ← comptes-rendus de réunion
│
├── 1_benchmark/         ← ÉTAPE 1 : les 15 cartes de problèmes, LE livrable du 31/01
│   │                       (intérieur imposé par le brief, ne pas réorganiser)
│   ├── BANQUE.md        ← vue d'ensemble des 15 problèmes + avancement
│   ├── CONVENTIONS.md   ← règles de la banque, métriques, outillage (à lire en premier)
│   ├── p01_soufflerie/ … p15_microcentrale/   ← un dossier par problème
│   ├── _template/       ← squelette pour créer un nouveau problème
│   ├── _tools/          ← scripts : résultats, prompts, appels LLM, notation, paquet
│   ├── prompts/         ← les 45 prompts générés (15 problèmes × 3 stratégies)
│   └── reponses/        ← réponses des LLM, brutes, code rendu, fiches notées
│
├── 2_agent_bonus/       ← ÉTAPE 2 : le bonus (agent correcteur), voir 2_agent_bonus/README.md
│   ├── 1_cadrage/         ← consignes du bonus (PDF) et plan de la démo
│   ├── 2_prototype/       ← mise au point : première pipeline, cas, expériences, journal
│   ├── 3_problemes_durcis/← 19 problèmes plus durs (X01-X19) pour tester l'agent
│   ├── 4_version_finale/  ← la boucle à rendre, campagnes et résultats
│   └── 5_demo/            ← l'app Streamlit (+5)
│
└── 3_rapport/           ← ÉTAPE 3 : le rapport final du 28/02 (10 pages max)
```

### Dans chaque dossier de problème `1_benchmark/pNN_<nom>/`

| Fichier | Rôle | Livré ? |
|---|---|---|
| `description.md` | l'énoncé métier envoyé au LLM, sans vocabulaire du cours | oui |
| `data.csv` / `data.json` | scénarios et probabilités | oui |
| `reference.tex` | notre formulation mathématique de référence | oui |
| `reference.py` | le code RSOME qui résout et écrit `results.json` | oui |
| `results.json` | décision optimale, RP, WS, EEV, EVPI, VSS, contrôles | oui |
| `metadata.yaml` | classe, origine, difficulté, pièges visés | oui |
| `plan.md` | notes de travail, valeurs attendues, reste à faire | **non**, exclu du zip |

## Démarrer

```bash
git clone https://github.com/maximearnd/so-llm-benchmark.git
cd so-llm-benchmark
pip install -r requirements.txt

# Recalculer la référence d'un problème
python 1_benchmark/p01_soufflerie/reference.py

# Régénérer les 45 prompts après modification d'une description.md
python 1_benchmark/_tools/faire_prompts.py

# Lancer une campagne LLM (clé OpenRouter dans l'environnement, jamais dans le code)
export OPENROUTER_API_KEY="sk-or-..."
python 1_benchmark/_tools/run_llm.py

# Préparer la notation à la main, puis scorer
python 1_benchmark/_tools/revue.py          # ouvre 1_benchmark/reponses/revue.html
python 1_benchmark/_tools/score.py --tout 1_benchmark/reponses/

# Construire le zip de rendu du 31/01
bash 1_benchmark/_tools/faire_paquet.sh
```

Sous Windows PowerShell, la clé se pose avec `$env:OPENROUTER_API_KEY = "sk-or-..."`.

## État au 18/12/2026

Les 15 problèmes ont leurs six fichiers et leur référence vérifiée. Une première campagne DeepSeek-flash (stratégies A et B, 30 appels) est dans `1_benchmark/reponses/`. Le détail est dans [1_benchmark/BANQUE.md](1_benchmark/BANQUE.md), la répartition du travail dans [TACHES.md](TACHES.md).
