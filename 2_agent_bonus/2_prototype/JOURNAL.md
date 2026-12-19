# Journal de développement de l'agent

Résolveur, agent et juge : DeepSeek-flash (`deepseek/deepseek-v4.1-flash-1017`) via OpenRouter. Coûts détaillés dans `journal_couts.csv`.

## Bilan au 18/12/2026

| | |
|---|---|
| Dépense | 0,10 $ réels au 18/12 ; 0,46 $ réels après la campagne d'attaque (plafond 1,10 $) |
| Cas de la banque traités | 3 réponses fausses : P05 B, P11 B, P14 A |
| Corrigés en un tour | **2 sur 3** : P05 B et P14 A, qui passent de faux à juste |
| Non corrigé | P11 B, à cause d'une ambiguïté de la carte, voir plus bas |
| Faux positifs de l'agent (v3) | **0 sur 2** réponses justes relues |
| Erreurs attrapées par l'agent (v3) | **2 sur 2** |
| Problèmes durcis | X01 et X02, résolus du premier coup par DeepSeek, en stratégies A et B |

## Chronologie

**Tour réel n° 1, P11 B (instructions v1).** Le feedback a fait passer la décision CVaR de 5 à 2 (juste) ; la décision en espérance est passée de 3 à 2 (la référence dit 1). Le juge déclarait « amélioré, juste », parce que `score.py` ne note qu'une décision par carte.
→ Juge : décisions secondaires des cartes qui posent deux questions (P11, P14), dans `evaluation_complement.json`.

**Expérience 1 (`experiences/exp01_trois_cas`), instructions v2, contrôle `questions_toutes_repondues`.**
- P05 B : le LLM avait inventé une hypothèse (« le surplus est jeté à l'usine ») qui contredit « at most 70,000 litres ». L'agent cite la phrase, le LLM conclut à l'infaisabilité : **faux → juste**.
- P14 A : une seule des deux quantités demandées figurait dans le JSON. Le contrôle l'a signalé, le LLM a donné 340 et 280 : **faux → juste**.
- P11 B : décisions inchangées (3 et 5). **Équivalent**.
- Deux bugs de mesure trouvés ici : des noms de décision inconnus de `alias.json` faisaient rater le regret de P14, et le chiffrage « écart entre les deux plans » (1 680 €) n'était pas accepté. Les deux sont corrigés côté évaluation, sans toucher aux fichiers de Thibault. Le juge LLM ne tranche plus que si les métriques ne le peuvent pas : il donnait « amélioré » sur P11 sur la seule structure, alors que la décision n'avait pas bougé.

**Problèmes durcis X01 et X02 (`problemes/`).** Ce sont des problèmes à trois étapes (canons, puis moniteurs selon la neige de décembre, puis intérimaires selon l'affluence). X02 ajoute des probabilités à inverser par Bayes à partir de comptages et une exigence « 10 pistes sur 12 ouvertes dans 85 % des hivers ». Chaque piège coûte de 1 à 3 % de regret ou rend la décision inadmissible. Les références sont vérifiées par énumération et par MILP, et concordent. DeepSeek trouve l'optimum exact sur X01 (B) et sur X02 (A et B).
→ Constat : sur des problèmes bien spécifiés et de petite taille, DeepSeek-flash énumère tout en code et ne se trompe pas. Ses erreurs viennent de la lecture du texte : hypothèse inventée, question oubliée, ambiguïté.

**Bug de la pipeline trouvé par X02 A.** Le JSON final était donné sans balise de code : l'extraction le ratait, et l'agent aurait reproché un défaut inexistant. L'extraction lit maintenant aussi un JSON sans balise. Le même bug touche `benchmark/_tools/run_llm.py` : **P12 A de la campagne était juste**, il n'y avait pas d'erreur du LLM.

**Expérience 2 (`experiences/exp02_relecture_seule`), test des faux positifs.**
- Avec v2, l'agent attaquait 2 réponses justes sur 3. Sur X02 A, il affirmait, par un calcul de tête, que 12 moniteurs était sous-optimal, ce qui est faux. Sur P10 B, il réclamait des corrections de présentation.
- Avec v3 (seulement des erreurs de modélisation par rapport au texte, jamais un « c'est sous-optimal » tiré de ses calculs, rien sur la présentation ; contrôle `code_present` seulement si le prompt demande du code), l'agent répond « RIEN A CORRIGER » sur les 2 justes et attrape les 2 fausses.

## Points à remonter au groupe

1. **P11 (carte de Thibault) est ambiguë.** L'énoncé dit qu'un rechange coûte 18 000 € et dure cinq ans, mais la référence impute ces 18 000 € à un seul hiver. DeepSeek raisonne sur un cycle de cinq ans, ce qui défend une autre réponse. À trancher avant le gel du 20/01.
2. **`run_llm.py` rate les blocs JSON sans balise** : P12 A est compté comme inexploitable à tort.
3. Les noms de décision varient d'une réponse à l'autre : `alias.json` devra être complété à chaque campagne, sinon le regret n'est pas calculé.

## Pistes suivantes

- Pour montrer une amélioration mesurable, il faut des réponses fausses en quantité : les modèles du brief (GPT-6, Gemini, DeepSeek-V4-Pro), d'autres groupes, ou des énoncés qui piègent la lecture plutôt que le calcul.
- Contrôles SO déterministes encore à écrire : E1 (comparaison à la solution du modèle moyen), E6 (violation simulée), E7 (CVaR recalculée). Ils demandent un contrat de sortie qui donne accès au modèle du LLM.

## Campagne d'attaque (18/12/2026, suite) : 17 problèmes durs, 3 itérations

Objectif : mettre la pipeline en échec. Problèmes X03 à X19 écrits par Claude (IA, déclaré),
références vérifiées par énumération exhaustive, chacun avec un piège chiffré (regret ou
infaisabilité si on y tombe). Résolution, agent et juge : DeepSeek-flash via la clé.
Coût de la campagne : 0,36 $ réels (plafond fixé : 1 $). Le budget compte maintenant le coût
réel (`reglages.BUDGET_USD = 1.10`, dont 0,10 $ dépensés avant).

| Problème | Piège |
|---|---|
| X03 géothermie | Bayes avec statistiques données dans les deux sens, prix de revente qui dépend du rapport, recours |
| X04 vestes | trois commandes, stock reporté, demande markovienne |
| X05 groupes électrogènes | contrainte en probabilité conjointe (pas deux contraintes séparées) |
| X06 contrats | CVaR 90 % avec un atome coupé par le seuil |
| X07 festival | EVPI avec premier niveau entier |
| X08 ferries | probabilité de panne qui dépend de la décision |
| X09 pharmacie | recours impossible en cas de grève : contrainte induite |
| X10 entrepôt | énoncé en français, décision catégorielle, distracteurs |
| X11 crème solaire | remise sur toutes les unités (non convexe), clients convertis en flacons |
| X12 centre d'appels | probabilités en cotes, quatre décisions dont trois conditionnelles |
| X13 respirateurs | problème infaisable (la bonne réponse le dit) |
| X14 blé | calendrier : semis avant la prévision, irrigation après |
| X15 eau | cinq chiffres demandés (décision, coût, probabilité, VSS, EVPI) |
| X16 atelier | 24 scénarios en tableau, capacité partagée, heures sup. inutiles |
| X17 paella | ventes censurées par le stock |
| X18 location de skis | corrélation parfaite dite en mots, ressource de recours partagée |
| X19 paniers | fil de mails avec corrections, unités mélangées, lignes « --- » dans l'énoncé |

### Itération 1 (`experiences/exp03_attaque_it1`) : X03-X12, stratégie B

- Résolveur : 9 sur 10 justes du premier coup. X10 : **réponse vide** (18 000 tokens de
  raisonnement, aucun texte). La boucle l'a réparée (inexploitable → juste).
- Agent : « RIEN A CORRIGER » sur les 9 réponses justes.
- Failles corrigées : réessai automatique d'une réponse vide (`llm.py`) ; le bilan donne
  l'état des cas laissés tels quels ; le contrôle des questions lit toute phrase en « ? », en
  toute langue (il ne voyait que « How many/much »), en comptant `objective_value` comme une
  réponse (sinon faux positif sur P15).

### Itération 2 (`experiences/exp04_attaque_it2`) : X13-X16 en B, X03-X16 en stratégie A

- Résolveur : 18 sur 18 justes, y compris l'infaisable X13 et en stratégie A, sans code.
- Le juge, lui, a craqué : X15 compté faux alors que les cinq chiffres étaient justes, parce
  que la clé `savings_vs_average_deficit_plan_EUR` ne ressemblait pas au motif de la VSS.
  → Repli : quand un motif ne trouve pas une clé, un appel LLM associe les chiffres demandés
  (noms et descriptions, jamais les valeurs de référence) aux clés de la réponse, avec cache
  (`cache_cles.json`). Indispensable pour les problèmes d'autres équipes.
- Juge étendu : problème infaisable (`"infaisable": true`), valeur demandée (EVPI) comparée
  à `objective_value`, chiffres secondaires (`valeurs_secondaires`).
- Agent : une remarque sur 18 réponses justes (X11 A : modèle binomial au lieu d'une
  composition fixe des clients). Remarque fondée, décision inchangée, verdict « équivalent ».
- Référence X14 corrigée : elle supposait des hectares entiers que le texte n'impose pas
  (le LLM trouvait mieux : 700 / 9 ha).

### Itération 3 (`exp05` à `exp07`) : données piégées et injection de fautes

- X17-X19 en A et B : 6 sur 6 justes. DeepSeek-flash lit bien les textes, même piégés.
- Comme le résolveur ne se trompe presque plus, j'ai mesuré le rappel de l'agent par
  **injection de fautes** (`fautes/injecter.py`). Un message système caché impose au
  résolveur une erreur connue (Bayes inversé, contraintes séparées, grève ignorée, ventes
  prises pour la demande, indépendance). Le dossier de cas ne garde que le prompt propre.
- `exp05` : l'agent nomme exactement les 6 fautes, en citant le texte ; 5 sur 5 corrigées.
  Aucun faux positif sur les 6 réponses justes.
- `exp06`, témoin : avec un feedback neutre (« vérifie ta réponse »), 5 sur 5 corrigées
  aussi. Le protocole était biaisé : le nouvel essai ne contenait plus la consigne fautive.
- `exp07`, **faute persistante** : la consigne fautive reste dans la conversation au nouvel
  essai, comme un modèle qui croit à sa lecture. **Agent : 5 sur 5 corrigées. Neutre : 0 sur 5.**
  C'est la preuve que le contenu du feedback compte, pas seulement le fait de redemander.
- Failles corrigées : collision du séparateur `---` (X19 en contient), le contrôle des
  questions coupe maintenant au dernier séparateur ; deux réponses fausses avec la même
  décision sont « équivalentes » (le juge disait « indéterminé ») ; l'agent ne réclame plus
  de code quand la réponse n'en a pas.

### Ce que la campagne établit

- Sur des énoncés propres, petits et bien posés, DeepSeek-flash ne se trompe presque pas
  (33 sur 34 réponses justes, la seule erreur étant une réponse vide). Ses erreurs réelles
  (P05, P14, P11 de la banque) viennent de lectures discutables, pas de calculs.
- L'agent v3 : 1 remarque sur 33 réponses justes, sans dégât ; 6 fautes sur 6 diagnostiquées ;
  5 sur 5 corrigées face à une erreur persistante, contre 0 sur 5 sans diagnostic.
- Les failles trouvées étaient presque toutes dans la **mesure et la robustesse** : réponse
  vide, lecture des clés, langue, séparateur, verdicts.

### Limites et pistes

- Les fautes injectées laissent une trace dans le texte (l'hypothèse est écrite). Une erreur
  muette, seulement dans le code, n'est pas encore testée : prochaine attaque.
- Pas de répétition (un essai par cas) : la variance du résolveur n'est pas mesurée.
- Les problèmes durs sont petits et énumérables. Un problème plus grand, où le LLM doit
  écrire un vrai LP, reste à essayer.
