"""Transforme une campagne de benchmark/reponses/ (format de run_llm.py) en dossiers de cas
pour la pipeline : agent/cas/<modele>_<PNN>_<strat>_<essai>/ avec prompt.txt, reponse.md,
infos.json. Ne modifie rien dans benchmark/. Un dossier déjà présent est laissé tel quel.

    python agent/convertir_campagne.py
"""
import glob
import json
import os

AGENT = os.path.dirname(os.path.abspath(__file__))
BENCHMARK = os.path.join(os.path.dirname(os.path.dirname(AGENT)), "1_benchmark")
STRATEGIES = {"A": "A_naif", "B": "B_structure", "C": "C_autocritique"}


def convertir(sortie=os.path.join(AGENT, "cas")):
    faits = 0
    for fiche in sorted(glob.glob(os.path.join(BENCHMARK, "reponses", "*.json"))):
        f = json.load(open(fiche, encoding="utf-8"))
        nom = os.path.splitext(os.path.basename(fiche))[0]
        dossier = os.path.join(sortie, nom)
        if os.path.exists(dossier) or not f.get("_brut"):
            continue
        brut = json.load(open(os.path.join(BENCHMARK, "reponses", f["_brut"]), encoding="utf-8"))
        reponse = brut["choices"][0]["message"]["content"]
        prompt = open(os.path.join(BENCHMARK, "prompts",
                                   f"{f['problem']}_{STRATEGIES[f['strategy']]}.txt"),
                      encoding="utf-8").read()
        os.makedirs(dossier)
        open(os.path.join(dossier, "prompt.txt"), "w", encoding="utf-8").write(prompt)
        open(os.path.join(dossier, "reponse.md"), "w", encoding="utf-8").write(reponse)
        json.dump({"probleme": f["problem"], "modele": f["llm"], "strategie": f["strategy"],
                   "essai": f["run"], "tour": 1, "racine": nom,
                   "modele_resolveur": f.get("_model_slug"), "source": f"benchmark/reponses/{nom}.json"},
                  open(os.path.join(dossier, "infos.json"), "w", encoding="utf-8"),
                  indent=2, ensure_ascii=False)
        faits += 1
    print(f"{faits} dossier(s) créé(s) dans {os.path.relpath(sortie)}")


if __name__ == "__main__":
    convertir()
