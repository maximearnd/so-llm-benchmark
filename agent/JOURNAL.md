# Journal de développement de l'agent

Résolveur, agent et juge : DeepSeek-flash (`deepseek/deepseek-v4.1-flash-1017`) via OpenRouter. Coûts détaillés dans `journal_couts.csv`.

## Bilan au 18/12/2026

| | |
|---|---|
| Dépense | 1,44 $ en équivalent Haiku (plafond 2 $), soit environ 0,10 $ réellement facturé |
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
