"""Ecrivain partage de results.json, au schema impose par le brief (slide 16).

Chaque reference.py appelle ecrire() en fin de main. Le fichier atterrit a cote du
reference.py appelant.
"""
import json
import os
from datetime import date


def _py(o):
    """Convertit les types numpy en types Python serialisables en JSON."""
    if isinstance(o, dict):
        return {str(k): _py(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_py(v) for v in o]
    if hasattr(o, "item") and getattr(o, "shape", ()) == ():
        return _py(o.item())
    if hasattr(o, "tolist"):
        return _py(o.tolist())
    return o


def ecrire(fichier_appelant, id, sens, decision, objective=None, checks=None,
           out_of_sample=None, solver="RSOME 1.3.1 / scipy linprog", runtime_s=None,
           notes=None):
    """sens : 'min' ou 'max'. objective : dict RP/WS/EEV, EVPI et VSS sont deduits."""
    obj = {"RP": None, "WS": None, "EEV": None, "EVPI": None, "VSS": None}
    if objective:
        obj.update({k: (None if v is None else round(float(v), 4))
                    for k, v in objective.items()})
        rp, ws, eev = obj["RP"], obj["WS"], obj["EEV"]
        if rp is not None and ws is not None:
            obj["EVPI"] = round(rp - ws if sens == "min" else ws - rp, 4)
        if rp is not None and eev is not None:
            obj["VSS"] = round(eev - rp if sens == "min" else rp - eev, 4)

    ctrl = list(checks or [])
    if objective and all(obj[k] is not None for k in ("RP", "WS", "EEV")):
        rp, ws, eev = obj["RP"], obj["WS"], obj["EEV"]
        ordre = (ws <= rp + 1e-6 <= eev + 1e-6) if sens == "min" \
            else (eev <= rp + 1e-6 <= ws + 1e-6)
        libelle = "ordre WS <= RP <= EEV" if sens == "min" else "ordre EEV <= RP <= WS"
        ctrl.insert(0, {"name": libelle, "expected": True, "obtained": bool(ordre),
                        "ok": bool(ordre)})

    doc = {
        "id": id,
        "sense": sens,
        "solver": solver,
        "runtime_s": runtime_s,
        "first_stage_decision": decision,
        "objective": obj,
        "checks": ctrl,
        "out_of_sample": out_of_sample or {"n_samples": None, "mean_cost": None,
                                           "violation_rate": None},
        "generated_by": "reference.py",
        "date": date.today().isoformat(),
    }
    if notes:
        doc["notes"] = notes
    chemin = os.path.join(os.path.dirname(os.path.abspath(fichier_appelant)), "results.json")
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(_py(doc), f, indent=2, ensure_ascii=False)
        f.write("\n")
    tous = all(c.get("ok") for c in ctrl) if ctrl else None
    print(f"\nresults.json ecrit ({len(ctrl)} controles"
          f"{', tous OK' if tous else ', VOIR LES CONTROLES' if tous is False else ''})")
    return chemin


def brancher():
    """A appeler en tete de reference.py : rend _tools importable."""
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_tools"))
