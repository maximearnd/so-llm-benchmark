# Prompts assembles

Genere par `_tools/faire_prompts.py` a partir des `description.md` et `data.csv`.
Ne pas editer a la main : rien d'autre que ces deux fichiers et les gabarits de
`_tools/prompts.md` ne doit entrer dans un prompt.

| Carte | Strategie A (naif) | Strategie B (structure) | Strategie C (auto-critique) |
|---|---|---|---|
| P01 | `P01_A_naif.txt` | `P01_B_structure.txt` | `P01_C_autocritique.txt` |
| P02 | `P02_A_naif.txt` | `P02_B_structure.txt` | `P02_C_autocritique.txt` |
| P03 | `P03_A_naif.txt` | `P03_B_structure.txt` | `P03_C_autocritique.txt` |
| P04 | `P04_A_naif.txt` | `P04_B_structure.txt` | `P04_C_autocritique.txt` |
| P05 | `P05_A_naif.txt` | `P05_B_structure.txt` | `P05_C_autocritique.txt` |
| P06 | `P06_A_naif.txt` | `P06_B_structure.txt` | `P06_C_autocritique.txt` |
| P07 | `P07_A_naif.txt` | `P07_B_structure.txt` | `P07_C_autocritique.txt` |
| P08 | `P08_A_naif.txt` | `P08_B_structure.txt` | `P08_C_autocritique.txt` |
| P09 | `P09_A_naif.txt` | `P09_B_structure.txt` | `P09_C_autocritique.txt` |
| P10 | `P10_A_naif.txt` | `P10_B_structure.txt` | `P10_C_autocritique.txt` |
| P11 | `P11_A_naif.txt` | `P11_B_structure.txt` | `P11_C_autocritique.txt` |
| P12 | `P12_A_naif.txt` | `P12_B_structure.txt` | `P12_C_autocritique.txt` |
| P13 | `P13_A_naif.txt` | `P13_B_structure.txt` | `P13_C_autocritique.txt` |
| P14 | `P14_A_naif.txt` | `P14_B_structure.txt` | `P14_C_autocritique.txt` |
| P15 | `P15_A_naif.txt` | `P15_B_structure.txt` | `P15_C_autocritique.txt` |

## Mode d'emploi

1. Une conversation neuve par essai, sans historique, temperature par defaut.
2. Coller le fichier A ou B tel quel, sans rien ajouter.
3. Pour la strategie C, enchainer le fichier C dans la meme conversation que B.
4. Recopier le bloc JSON final de la reponse dans
   `reponses/<llm>_<PNN>_<strategie>_<essai>.json`, completer `structure` a
   l'aide de `_tools/grille_notation.md`, puis lancer `_tools/score.py` dessus.
