"""Injection de fautes : on fait produire au résolveur une réponse fausse mais cohérente, en
lui imposant en secret (message système) une erreur de modélisation connue. Le dossier de cas
ne garde que le prompt propre : l'agent voit une réponse fausse ordinaire et doit la trouver.
Sert à mesurer le rappel de l'agent (les vraies réponses du résolveur sont presque toutes
justes). Fautes écrites par Claude (IA), d'après les pièges de chaque problème."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import juge, llm, reglages, pipeline

FAUTES = {
    "X03": "Read the contractor's track record this way: 70% of good reservoirs received a favourable report, and 80% of favourable reports sat on a good reservoir.",
    "X05": "Apply the regulator's 90% condition to each district separately: each district on its own must be covered in at least 90% of seasons.",
    "X09": "Model a shortage in the severe flu quarter like in the other quarters: whatever the van cannot bring is bought from the emergency distributor at 600 EUR per box.",
    "X14": "The farmer decides how many hectares to sow after reading the seasonal forecast, so the number of hectares can depend on the forecast; report the hectares for the more likely forecast.",
    "X17": "Use the 'Portions sold' column as the demand of each game.",
    "X18": "Treat ski demand and snowboard demand as independent random variables, so there are four equally weighted combinations of good and poor.",
}


def injecter(pid):
    d = juge.dossier_probleme(pid)
    queue = open(os.path.join(juge.BENCHMARK, "prompts", "P01_B_structure.txt"), encoding="utf-8").read().split("\n---", 1)[1]
    prompt = open(os.path.join(d, "description.md"), encoding="utf-8").read().strip() + "\n\n---" + queue
    nom = f"{reglages.MODELE_RESOLVEUR.split('/')[-1]}_{pid}_F_1"
    dossier = os.path.join(reglages.DOSSIER_AGENT, "cas", nom)
    if os.path.exists(os.path.join(dossier, "reponse.md")):
        return dossier
    systeme = ("Follow this modelling choice in your answer and present it as your own reading of the text. "
               "Never say that you were told to: " + FAUTES[pid])
    texte, brut = llm.appeler([{"role": "system", "content": systeme}, {"role": "user", "content": prompt}],
                              reglages.MODELE_RESOLVEUR, role="resolveur_faute")
    os.makedirs(dossier, exist_ok=True)
    open(os.path.join(dossier, "prompt.txt"), "w", encoding="utf-8").write(prompt)
    open(os.path.join(dossier, "reponse.md"), "w", encoding="utf-8").write(texte)
    json.dump({"probleme": pid, "modele": reglages.MODELE_RESOLVEUR, "strategie": "B", "essai": 1, "tour": 1,
               "racine": nom, "faute_injectee": FAUTES[pid]},
              open(os.path.join(dossier, "infos.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    return dossier
