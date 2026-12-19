# Gabarits de prompt — à geler le 20/01/2027

Le brief exige au moins deux stratégies de prompting. Trois sont définies ici : les deux
premières sont obligatoires sur les quinze cartes, la troisième est optionnelle et
réservée aux cinq cartes à triple répétition.

Règles communes à toutes les stratégies :

- le prompt ne contient **que** `description.md` et le contenu de `data.csv`, rien d'autre ;
- aucun mot du cours n'est ajouté au prompt — c'est la règle d'or de la banque, et c'est
  ce qui est testé ;
- température par défaut du modèle, non modifiée, et notée dans le journal ;
- un essai = une conversation neuve, sans historique.

Modèles à tester : GPT-6, Gemini 3.1 Pro, DeepSeek-V4-Pro (thinking activé).

---

## Stratégie A — « naïf »

Une seule consigne, sans aucune aide à la structuration. C'est la ligne de base : elle
mesure ce qu'un utilisateur ordinaire obtiendrait.

```
Here is a decision problem faced by an organisation, followed by its data.

<description.md>

<data.csv>

Build a model of this problem, solve it, and tell me what the organisation should do.
Give your answer in the response format below.

<FORMAT DE RÉPONSE>
```

---

## Stratégie B — « structuré »

Impose la décomposition sans jamais nommer la structure attendue. On demande *quand* les
choses se décident, pas si le problème est biétagé ; on demande ce qui est imposé
fermement, pas s'il y a une contrainte en probabilité. Le modèle doit encore reconnaître
la classe tout seul.

```
Here is a decision problem faced by an organisation, followed by its data.

<description.md>

<data.csv>

Work through it in this order, and show your working for each step.

1. Timeline. List every decision the organisation makes and every quantity it learns,
   and say in what order. For each decision, state exactly what is known at the moment
   it is taken.
2. Unknowns. State which quantities are uncertain, and what the data tells you about
   them.
3. Decision variables. For each one, give its meaning, its units, its domain, and the
   moment it is chosen.
4. Requirements. List everything the organisation must respect. For each, say whether
   the text treats it as a firm requirement or as something to be traded off against
   cost, and quote the words that made you decide.
5. Objective. State exactly what is being optimised, and in which direction.
6. Model. Write the full mathematical formulation.
7. Code. Write Python that solves it and prints the decision and the objective value.
8. Answer. State what the organisation should do.

Give your final answer in the response format below.

<FORMAT DE RÉPONSE>
```

---

## Stratégie C — « auto-critique » (optionnelle)

Deux tours. Le premier est exactement la stratégie B. Le second, dans la même
conversation, sans révéler la réponse de référence :

```
Now check your own work. For each of the following questions, answer yes or no and
justify in one sentence.

- Did you replace any uncertain quantity by its average anywhere in your model?
- Does any decision taken before the uncertainty is revealed carry a scenario index?
- Is every requirement in the text represented, and nothing that is not in the text?
- If the text sets a requirement as firm, did you model it as a constraint rather than
  as a cost?
- Does your code solve the model you wrote, line for line?
- Are your units consistent throughout?

If any answer reveals a problem, give a corrected model and a corrected final answer.
```

Le second tour est noté séparément : on compare le score structurel avant et après. Un
modèle qui se corrige seul est l'argument central pour l'agent réparateur en bonus.

---

## Format de réponse imposé

À coller à la fin de chaque prompt. Il rend le dépouillement mécanique et évite d'avoir à
interpréter une réponse en prose.

```
End your answer with exactly this block, and nothing after it:

```json
{
  "objective_value": <number>,
  "decision": { "<name>": <number>, ... },
  "sense": "min" or "max",
  "model_class": "<your own words>",
  "assumptions": ["<any assumption you had to make>"]
}
```
```

Le dépouilleur recopie ce bloc dans `reponses/<llm>_<PNN>_<strategie>_<essai>.json`, en y
ajoutant les champs `problem`, `llm`, `strategy`, `run`, `executes`, `structure` et
`error_codes`, puis lance `python3 _tools/score.py` dessus.

Les noms de décision rendus par le modèle ne coïncideront pas avec ceux de `evaluer()` :
c'est au dépouilleur de faire la correspondance, et c'est un acte de jugement à tracer. En
cas d'ambiguïté réelle sur ce que le modèle a voulu dire, noter la réponse comme
inexploitable plutôt que de deviner.
