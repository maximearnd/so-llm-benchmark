#!/usr/bin/env python3
"""Assemble les prompts a donner aux LLM, a partir des description.md seuls.

Le prompt est la prose du gestionnaire et rien d'autre : pas de separateurs, pas de table
de donnees recollee. Les quinze descriptions portent tous leurs chiffres dans le texte,
c'est une propriete a preserver si l'une d'elles est retouchee. Seul s'y ajoute le bloc de
format de reponse, qui ne revele rien de la structure et rend le depouillement mecanique.

Un fichier par carte et par strategie dans prompts/, pret a copier-coller. Le contenu
des gabarits vient de _tools/prompts.md : si celui-ci change, regenerer ici.

    python3 _tools/faire_prompts.py
"""
import os

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SORTIE = os.path.join(RACINE, "prompts")

FORMAT = """End your answer with exactly this block, and nothing after it. Give it even if
you conclude that the problem has no solution: in that case say so in "model_class" and in
"assumptions", and leave "decision" empty.

```json
{
  "objective_value": <number>,
  "objective_label": "<what that number is, with its unit>",
  "decision": { "<name>": <number>, ... },
  "sense": "min" or "max",
  "model_class": "<your own words>",
  "assumptions": ["<any assumption you had to make>"]
}
```

If the question above asks for more than one figure, put one named entry per figure in
"decision", and answer the last question asked in "objective_value"."""

A = """{description}

---

Answer the question above. {format}"""

B = """{description}

---

Answer the question above. Work through it in this order, and show your working for each step.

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

{format}"""

C = """Now check your own work. For each of the following questions, answer yes or no and
justify in one sentence.

- Did you replace any uncertain quantity by its average anywhere in your model?
- Does any decision taken before the uncertainty is revealed carry a scenario index?
- Is every requirement in the text represented, and nothing that is not in the text?
- If the text sets a requirement as firm, did you model it as a constraint rather than
  as a cost?
- Does your code solve the model you wrote, line for line?
- Are your units consistent throughout?

If any answer reveals a problem, give a corrected model and a corrected final answer,
in the same response format as before."""


def cartes():
    for d in sorted(os.listdir(RACINE)):
        chemin = os.path.join(RACINE, d)
        if not (os.path.isdir(chemin) and d[:1] == "p" and d[1:3].isdigit()):
            continue
        brut = open(os.path.join(chemin, "description.md"), encoding="utf-8").read().strip()
        # Le titre markdown est un artefact de fichier : un gestionnaire ne titre pas son
        # probleme. On ne garde que la prose.
        lignes = [l for l in brut.split("\n") if not l.startswith("#")]
        desc = "\n".join(lignes).strip()
        yield d, "P" + d[1:3], desc


if __name__ == "__main__":
    os.makedirs(SORTIE, exist_ok=True)
    n = 0
    index = ["# Prompts assembles\n",
             "Genere par `_tools/faire_prompts.py` a partir des `description.md` et `data.csv`.",
             "Ne pas editer a la main : rien d'autre que ces deux fichiers et les gabarits de",
             "`_tools/prompts.md` ne doit entrer dans un prompt.\n",
             "| Carte | Strategie A (naif) | Strategie B (structure) | Strategie C (auto-critique) |",
             "|---|---|---|---|"]
    for dossier, pid, desc in cartes():
        for nom, gabarit in (("A_naif", A), ("B_structure", B)):
            txt = gabarit.format(description=desc, format=FORMAT)
            f = f"{pid}_{nom}.txt"
            open(os.path.join(SORTIE, f), "w", encoding="utf-8").write(txt + "\n")
            n += 1
        f = f"{pid}_C_autocritique.txt"
        open(os.path.join(SORTIE, f), "w", encoding="utf-8").write(
            f"# Second tour, a envoyer dans la MEME conversation que {pid}_B_structure.txt\n"
            f"# Ne pas renvoyer l'enonce.\n\n" + C + "\n")
        n += 1
        index.append(f"| {pid} | `{pid}_A_naif.txt` | `{pid}_B_structure.txt` "
                     f"| `{pid}_C_autocritique.txt` |")
    index += ["", "## Mode d'emploi", "",
              "1. Une conversation neuve par essai, sans historique, temperature par defaut.",
              "2. Coller le fichier A ou B tel quel, sans rien ajouter.",
              "3. Pour la strategie C, enchainer le fichier C dans la meme conversation que B.",
              "4. Recopier le bloc JSON final de la reponse dans",
              "   `reponses/<llm>_<PNN>_<strategie>_<essai>.json`, completer `structure` a",
              "   l'aide de `_tools/grille_notation.md`, puis lancer `_tools/score.py` dessus."]
    open(os.path.join(SORTIE, "INDEX.md"), "w", encoding="utf-8").write("\n".join(index) + "\n")
    print(f"{n} prompts ecrits dans prompts/ (+ INDEX.md)")
