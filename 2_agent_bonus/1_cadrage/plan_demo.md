# Plan de la démo Streamlit (palier +5)

Statut : réalisé, voir `../5_demo/`. Les chemins de ce plan datent d'avant le rangement par étape. Rédigé le 18/12/2026.

## 1. Ce qui est demandé

- Brief, slide 15 : « +5 : Clear improvement on another group's and unseen problems, plus a demo (online streamlit app, etc.) ».
- Notre document de bonus, étape 7 : une app en ligne où l'on colle un énoncé et voit les tours, les contrôles et la réponse finale. La clé API reste secrète côté serveur, jamais dans le repo.
- La démo ne remplace pas les chiffres. Elle les rend visibles et laisse le prof tester l'agent sur un problème à lui. Cela correspond exactement aux « unseen problems ».

## 2. Ce que le prof veut voir (à sa place)

Il ouvre un lien, sans rien installer, entre deux copies à corriger. En trois minutes, il doit pouvoir répondre à cinq questions :

1. **Qu'est-ce que la boucle ?** Le schéma de la slide 14, avec nos propres mots et nos contrôles.
2. **Est-ce qu'elle attrape de vraies erreurs de SO ?** Un cas où l'erreur est une faute de modélisation (EV à la place du recours, contrainte ferme traitée comme un coût, mauvaise lecture d'une probabilité), où l'agent cite l'énoncé et où la réponse corrigée est juste.
3. **Est-ce qu'elle ne casse pas ce qui marche ?** Une réponse juste sur laquelle l'agent répond « rien à corriger ».
4. **Est-ce prouvé, pas seulement montré ?** Des chiffres appariés : B contre C contre agent, sur trois jeux (notre banque, celle d'un autre groupe, des inédits). Les fautes injectées : 5/5 corrigées par l'agent, 0/5 par un retour neutre.
5. **Est-ce que ça marche sur MON problème ?** Une zone où il colle un énoncé et regarde la boucle tourner en direct.

Ce qu'il ne veut pas :
- une app qui plante ou tourne 5 minutes sans rien afficher ;
- une démo « en direct » où rien ne se passe. DeepSeek-flash répond juste 33 fois sur 34 sur nos problèmes, donc un essai au hasard finit presque toujours par « rien à corriger » ;
- des chiffres sans dire d'où ils viennent ;
- une impression de triche. L'agent ne doit visiblement pas voir la référence, et l'injection de faute doit être annoncée comme telle.

**Conséquence de conception.** Le cœur de la démo est le **rejeu** de cas enregistrés : il est instantané, gratuit, ne peut pas tomber en panne et choisit les cas parlants. Le **direct** sert à la preuve de généralisation (son problème à lui) et à la transparence. Il propose aussi, en option clairement signalée, d'injecter une faute connue pour voir la réparation en direct.

## 3. Organisation de l'app (5 pages)

Navigation par `st.navigation`, une page par fichier. La langue est à trancher (voir section 9) ; ce plan suppose une interface en anglais, comme le cours.

### Page 1 « Overview » (la page d'arrivée)
- Une phrase : « An agent that reads an LLM's stochastic-programming answer, runs its code, checks it against our error taxonomy and sends targeted feedback until the answer is fixed. »
- Le schéma de la boucle, cliquable étape par étape : LLM formulates → code runs → SO checks → corrective agent → feedback.
- Quatre tuiles de chiffres, lues dans les résultats (jamais écrites à la main) :
  - fautes injectées corrigées (agent contre neutre) ;
  - réponses justes dégradées (0) ;
  - écart B → agent sur notre banque ;
  - coût moyen d'un essai et nombre moyen de tours.
- Trois boutons : « Replay a case », « Try it live », « See the numbers ».

### Page 2 « Replay » (le cœur)
- Liste de 5 à 6 cas choisis, chacun avec une ligne d'explication :

  | Cas | Ce qu'il montre |
  |---|---|
  | X17, faute « ventes au lieu de demande » | E-taxonomie : l'agent cite le tableau de l'énoncé, la décision change, le regret tombe à 0 |
  | X05, faute « 90 % par district au lieu de conjoint » | Contrainte en probabilité mal lue (L06) ; réparée en un tour |
  | Même faute, retour neutre | Le contraste : « vérifie ta réponse » ne suffit pas |
  | X13 (infaisable) | Diagnostic d'infaisabilité correct, l'agent ne force pas une réponse |
  | P05 ou une carte P juste | « Rien à corriger » : l'agent ne dégrade pas |
  | Un cas de la banque d'un autre groupe | Généralisation, dès qu'on l'aura |

- Pour chaque cas, une **frise des tours** (le composant central, partagé avec la page 3) :
  - en-tête de tour : numéro, condition, coût, durée ;
  - pastilles des contrôles (FORMAT, EXEC, E10, E8 : ✅ / ❌ / —) avec la preuve au survol ;
  - le bloc `decision` du JSON en tableau, **avec les valeurs changées depuis le tour précédent surlignées** ;
  - le code et sa sortie d'exécution, repliés ;
  - la réponse complète, repliée ;
  - le retour de l'agent, en bulle, avec ses citations de l'énoncé mises en évidence.
- À droite, un encadré séparé « Evaluation (reference never shown to the agent) » : état, regret, valeur attendue, pour chaque tour.
- Un curseur « tour 1 → tour N » permet de dérouler l'histoire pas à pas pendant une présentation.

### Page 3 « Try it live »
- Choix de l'énoncé :
  - une carte de notre banque (P01–P15) ;
  - un problème durci (X01–X19) ;
  - **« Paste your own problem »**, avec un champ texte et un rappel que la boucle ne reçoit que ce texte.
- Options :
  - nombre maximal de corrections (1 à 3, défaut 2) ;
  - comparer avec C (coûte un appel de plus) ;
  - **« Inject a known modelling fault »**, disponible seulement pour les 6 problèmes qui en ont une. Le texte de la faute est affiché tel quel : « the solver secretly receives this instruction and keeps it ». C'est le protocole « faute persistante » d'exp07.
- Pendant le calcul, `st.status` étape par étape (« LLM is formulating… », « Running its code… », « Checks… », « Agent is reviewing… »), puis la frise qui se remplit tour par tour. Un essai dure 1 à 3 minutes : l'affichage progressif est obligatoire.
- À la fin, si le problème a une référence, l'encadré d'évaluation apparaît. Sinon : « No reference: this is the unseen-problem case. Here are the checks and what changed. »
- Bouton « Download the trace » (zip des fichiers de trace), pour que le prof garde la preuve.

### Page 4 « Results »
- Une section par jeu d'évaluation, chacune lue dans `resultats/<campagne>/notes.csv` :
  - notre banque (+3) ;
  - banque d'un autre groupe (+4) ;
  - inédits (+5) ;
  - fautes injectées.
- Pour chacune :
  - le tableau du `bilan.md` (justes / fausses / inexploitables / regret / tours / coût, par condition) ;
  - un graphique en barres des taux de réponses justes B / C / agent ;
  - les verdicts appariés B → C et B → agent (améliore / équivalent / dégrade).
- La source de chaque chiffre (campagne, date, commit, modèle), et un lien vers la trace de chaque ligne quand on clique.
- Une section ne s'affiche que si sa campagne existe : la page grandit d'elle-même au fil des campagnes.

### Page 5 « How it works »
- Tableau des contrôles ↔ taxonomie du brief, et ce que fait l'agent pour les erreurs que les contrôles ne voient pas (E1, E3, E6… via la relecture).
- **Étanchéité** : ce que la boucle lit et ne lit pas, avec un renvoi au code (`boucle.py` n'importe pas `notation.py`).
- La consigne de l'agent, affichée telle quelle (`instructions/correcteur.md`).
- Le coût, le modèle utilisé, et le tag de la version figée (`agent-v1`).
- Les limites, dites franchement :
  - le résolveur se trompe rarement de lui-même, d'où l'injection de fautes pour mesurer le rappel ;
  - l'agent ne vérifie pas les calculs numériques ;
  - le code du LLM tourne sur le serveur, avec les protections de la section 6.

## 4. Changements à faire dans la version finale (petits, sans toucher aux performances)

1. **`boucle.resoudre(..., suivi=None, faute=None)`**
   - `suivi(evenement, donnees)` est appelé à chaque étape : début d'appel, tour terminé, retour de l'agent. Avec `suivi=None`, le comportement reste identique à l'octet près.
   - `faute` est un texte ajouté comme message système à **toutes** les requêtes au résolveur (faute persistante). Avec `faute=None`, rien ne change.
2. **`reponse.executer`** : le sous-processus reçoit un environnement **sans la clé** (`OPENROUTER_API_KEY` retirée), pour que le code du LLM ne puisse pas la lire sur le serveur. C'est vital en ligne et sans effet sur les résultats.
3. **`config.py`** : la clé peut venir de `st.secrets` en plus de la variable d'environnement et du fichier. Pour éviter que la boucle dépende de Streamlit, l'app copie le secret dans la variable d'environnement au démarrage.
4. **`fautes.json`** : les 6 fautes de `2_prototype/fautes/injecter.py`, déplacées en données, pour que la démo et la campagne s'en servent.
5. **`campagne.py --faute`** : une campagne « fautes injectées » au même format que les autres, pour que la page Results la lise comme les autres.

## 5. Fichiers de la démo

```
2_agent_bonus/5_demo/
  app.py              point d'entrée : st.navigation, secret → variable d'environnement, garde-fous de budget
  pages/
    1_overview.py
    2_replay.py
    3_live.py
    4_results.py
    5_how_it_works.py
  frise.py            le composant « frise des tours » (pages 2 et 3) : seul vrai code d'affichage
  donnees.py          lecture des traces, fiches, notes.csv, bilan ; aucune logique de boucle
  rejeu/              traces des cas choisis, produites par la version finale (même format que resultats/)
  requirements.txt    streamlit, numpy, scipy (ce que le code des LLM importe en pratique), pulp en option
  README.md           lancer en local, déployer, secrets
```

Règles :
- l'app n'importe que `boucle`, `notation`, `config` et `fautes.json`. Aucune logique de résolution n'est dupliquée ;
- `frise.py` prend une trace et l'affiche, rien d'autre : la même fonction sert au rejeu et au direct ;
- pas de fichier à la racine du repo. Streamlit Cloud lit `requirements.txt` à côté du point d'entrée.

## 6. Mise en ligne et sécurité

- **Hébergement** : Streamlit Community Cloud, branché sur le repo GitHub. Point d'entrée : `2_agent_bonus/5_demo/app.py`. La clé OpenRouter est dans les « Secrets » de l'app, jamais dans un fichier.
- **À vérifier** : le repo est privé. Community Cloud permet de déployer depuis un dépôt privé si le compte GitHub l'y autorise. Il faut confirmer les conditions actuelles au moment du déploiement.
- **Budget**, trois verrous, car l'app est publique et l'appel coûte de vrais dollars :
  1. un plafond global par jour (compteur en mémoire partagé entre sessions, par exemple 0,30 $), au-delà duquel le mode direct se désactive et seul le rejeu reste ;
  2. un nombre d'essais par session (par exemple 3) ;
  3. en option, un **code d'accès** dans les secrets, donné au prof et à la TA. Je le recommande : il protège la clé sans gêner le correcteur.
  - Une limite de dépense sur la clé OpenRouter elle-même sert de dernier filet. C'est un réglage du compte, à faire par toi.
- **Code du LLM exécuté sur le serveur** :
  - sous-processus isolé (`-I`), dossier temporaire, délai de 120 s, environnement sans la clé ;
  - le conteneur de Streamlit Cloud est jetable ;
  - c'est dit en page 5. Pas de vrai bac à sable : acceptable pour une démo académique, à mentionner dans le rapport.
- **Taille des énoncés collés** : environ 8 000 caractères au plus, pour éviter les abus et les coûts.

## 7. Étapes de développement

| # | Étape | Fini quand | Coût API |
|---|---|---|---|
| 1 | Crochets `suivi` et `faute` dans `boucle.py`, environnement sans clé, `fautes.json` | non-régression : les 74 cas et les 15 prompts B inchangés ; `suivi=None` donne une trace identique | 0 |
| 2 | `frise.py` + `donnees.py`, page Replay sur `resultats/test_e2e` | les 3 cas du test s'affichent proprement en local | 0 |
| 3 | Produire `rejeu/` : fautes injectées (agent et neutre), un cas infaisable, un cas juste | 5 à 6 traces parlantes, choisies à la main après lecture | ≈ 0,05 $ |
| 4 | Page Live avec `st.status`, injection de faute, encadré d'évaluation, téléchargement | un essai complet en local, affichage progressif, budget respecté | ≈ 0,02 $ |
| 5 | Pages Overview, Results, How it works | chiffres lus dans les fichiers, aucun chiffre écrit à la main | 0 |
| 6 | Garde-fous : code d'accès, plafond par jour et par session, taille d'énoncé | refus propre une fois la limite atteinte, le rejeu marche toujours | 0 |
| 7 | Déploiement Streamlit Cloud, secrets, test depuis un autre appareil | lien public qui marche, clé absente du repo (grep `sk-or-v1`) | ≈ 0,02 $ |
| 8 | Après les campagnes officielles : Results se remplit, cas de l'autre groupe dans Replay | page Results complète sur les trois jeux | selon campagnes |

Ordre retenu : rejeu avant direct. Une démo sans direct reste montrable ; une démo sans rejeu ne l'est pas.

## 8. Ce que la démo ne fera pas

- Pas de choix du modèle résolveur dans l'interface : le benchmark est figé sur DeepSeek-flash. On peut l'ajouter plus tard en lecture seule.
- Pas de modification de la consigne de l'agent depuis l'app : la version montrée doit être la version figée.
- Pas de stockage des énoncés collés par les visiteurs, au-delà de la session.

## 9. Décisions à prendre avant de coder

1. **Langue de l'interface** : anglais, comme le cours et le prof (recommandé), ou français.
2. **Accès** : un code d'accès donné au prof et à la TA (recommandé), ou une app ouverte avec les seuls plafonds.
3. **Hébergement** : Streamlit Community Cloud depuis le repo (recommandé, gratuit), sous réserve que le dépôt privé soit accepté ; sinon un autre hébergeur.
