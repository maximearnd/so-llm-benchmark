"""
GreenCrate -- validation de la chaine RSOME sur l'exemple du brief.
Reference publiee : RP 1938.00, EEV 1916.40, WS 2086.50, VSS 21.60, EVPI 148.50.
Sens : MAXIMISATION. Donc EEV <= RP <= WS, VSS = RP - EEV, EVPI = WS - RP.
"""
import numpy as np
from rsome import ro

c, r, w, v = 2.10, 6.00, 4.80, 0.60
d = np.array([400.0, 550.0, 700.0])
p = np.array([0.30, 0.50, 0.20])
S = len(d)


def solve_rp():
    m = ro.Model()
    x = m.dvar()
    y = m.dvar(S)
    z = m.dvar(S)
    m.max(-c * x + (p * (r * d - w * y + v * z)).sum())
    m.st(x + y - z == d, x >= 0, y >= 0, z >= 0)
    m.solve(display=False)
    return m.get(), float(x.get())


def second_stage(x_fixed, d_s):
    """Profit du scenario d_s pour une commande x_fixed deja prise."""
    m = ro.Model()
    y = m.dvar()
    z = m.dvar()
    m.max(-c * x_fixed + r * d_s - w * y + v * z)
    m.st(x_fixed + y - z == d_s, y >= 0, z >= 0)
    m.solve(display=False)
    return m.get()


def solve_ws():
    vals = []
    for d_s in d:
        m = ro.Model()
        x = m.dvar()
        y = m.dvar()
        z = m.dvar()
        m.max(-c * x + r * d_s - w * y + v * z)
        m.st(x + y - z == d_s, x >= 0, y >= 0, z >= 0)
        m.solve(display=False)
        vals.append(m.get())
    return float(p @ np.array(vals)), vals


def solve_eev():
    dbar = float(p @ d)
    m = ro.Model()
    x = m.dvar()
    y = m.dvar()
    z = m.dvar()
    m.max(-c * x + r * dbar - w * y + v * z)
    m.st(x + y - z == dbar, x >= 0, y >= 0, z >= 0)
    m.solve(display=False)
    x_ev = float(x.get())
    eev = float(p @ np.array([second_stage(x_ev, d_s) for d_s in d]))
    return eev, x_ev


if __name__ == "__main__":
    rp, x_rp = solve_rp()
    ws, ws_each = solve_ws()
    eev, x_ev = solve_eev()
    print(f"RP  = {rp:10.2f}   x* = {x_rp:7.2f}")
    print(f"EEV = {eev:10.2f}   x_EV = {x_ev:7.2f}")
    print(f"WS  = {ws:10.2f}   par scenario = {[round(a,2) for a in ws_each]}")
    print(f"VSS  = RP - EEV = {rp - eev:8.2f}")
    print(f"EVPI = WS - RP  = {ws - rp:8.2f}")
    print(f"ordre EEV <= RP <= WS : {eev <= rp + 1e-6 <= ws + 1e-6}")
    attendu = dict(RP=1938.00, EEV=1916.40, WS=2086.50, VSS=21.60, EVPI=148.50)
    obtenu = dict(RP=rp, EEV=eev, WS=ws, VSS=rp - eev, EVPI=ws - rp)
    print("\n--- conformite a la reference publiee ---")
    for k, att in attendu.items():
        ok = abs(obtenu[k] - att) < 0.01
        print(f"{k:5s} attendu {att:9.2f}  obtenu {obtenu[k]:9.2f}  {'OK' if ok else 'ECART'}")
