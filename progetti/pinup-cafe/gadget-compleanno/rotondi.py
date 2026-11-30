#!/usr/bin/env python3
"""
Emozioni in 3D - snodati TONDI (non piatti): serpente e hot dog.

Gli snodi sono quelli collaudati di snodati.py (testa bombata in sede a C), nascosti al centro.
Il corpo è "scolpito" tondo: ogni segmento è intersecato con un tubo affusolato (loft) la cui
sezione è a goccia: base piatta stretta, fianchi a 45 gradi, sopra a cupola. Così è tondo a vista
ma si stampa sul piatto senza supporti.
Occhi a parte (bianco + pupilla nera, un colore per strato), da infilare nei fori della testa.
Uso: python3 rotondi.py [pose]
"""
import os, sys, glob
import numpy as np
from manifold3d import CrossSection, Manifold, JoinType
QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import snodati as S                                                   # noqa: E402
from snodati import catena, controlla, posa, salva                   # noqa: E402
from snodati2 import catena_lineare, profilo                          # noqa: E402
from genera_addobbi import (scrivi_3mf, COLORI, cerchio, estrudi, arrotonda, controlla_appoggio,
                            cambi_colore, logo_2d)                   # noqa: E402
sys.path.insert(0, os.path.join(QUI, "..", "..", "..", "strumenti"))
from marchio import logo_emozioni                                     # noqa: E402
R = JoinType.Round

def sezione(w, h, base=0.55, n=28, piatto_sopra=0.0):
    """Sezione a goccia nel piano (y,z): base piatta 2*base*w, fianchi a 45 gradi fino alla
    larghezza massima, poi cupola (semi-ellisse) fino all'altezza h."""
    b = base * w
    z45 = w - b                                     # quota della larghezza massima
    z45 = min(z45, h * 0.6)
    pts = [(b, 0.0), (w, z45)]
    rz = h - z45
    for t in np.linspace(0, np.pi / 2, n)[1:]:
        y = w * np.cos(t); z = z45 + rz * np.sin(t)
        if piatto_sopra and y < piatto_sopra: y = min(y, w * np.cos(t))
        pts.append((y, z))
    pts = pts + [(-y, z) for y, z in reversed(pts)]
    return np.array(pts)

def tubo(xs, ws, hs, base=0.55):
    """Loft lungo x: unione degli inviluppi di sezioni consecutive."""
    out = []
    prev = None
    for x, w, h in zip(xs, ws, hs):
        sec = sezione(max(w, 0.6), max(h, 0.8), base)
        pts = np.column_stack([np.full(len(sec), x), sec[:, 0], sec[:, 1]])
        if prev is not None:
            out.append(Manifold.hull_points(np.vstack([prev, pts])))
        prev = pts
    return Manifold.batch_boolean(out, __import__("manifold3d").OpType.Add) if hasattr(Manifold, "batch_boolean") else sum(out[1:], out[0])

def foro_occhio(p, d, diam=3.2, lung=7.0):
    d = np.array(d, float); d /= np.linalg.norm(d)
    rz = np.degrees(np.arctan2(d[1], d[0])); ry = np.degrees(np.arccos(d[2]))
    return Manifold.cylinder(lung, diam / 2, diam / 2, 32).translate([0, 0, -lung / 2]).rotate([0, ry, 0]).rotate([0, 0, rz]).translate(list(p))

def occhio(r_bianco, r_pupilla, perno=3.0):
    rev = lambda pr: Manifold.revolve(CrossSection([np.array(pr, float)]), 0, 360)
    h = r_bianco * 0.62
    bianco = rev([(0, 0), (r_bianco, 0), (r_bianco, 1.0), (r_bianco * 0.78, h * 0.85), (0, h)])
    bianco = bianco ^ Manifold.cube([40, 40, h * 0.85]).translate([-20, -20, 0])
    perno_m = Manifold.cylinder(3.0, perno / 2, perno / 2 - 0.15, 32).translate([0, 0, -3.0 + 0.01])
    nero = Manifold.cylinder(0.8, r_pupilla, r_pupilla, 48).translate([0, 0, h * 0.85 - 0.01])
    return (bianco + perno_m).translate([0, 0, 3.0]), nero.translate([0, 0, 3.0])

def con_tetto(seg, seg2d, snodi, HJ, T, h_tot=40.0):
    """seg: segmenti con snodi alti HJ. Aggiunge sopra HJ il corpo pieno (intersecato col tubo T):
    il padre copre lo snodo come un tetto, il figlio resta fuori dal tondo dello snodo. Le teste
    e i colli degli snodi si fermano 1 mm sotto il tetto."""
    out = []
    for i, m in enumerate(seg):
        for t in snodi:
            if t["figlio"] == i:
                c = t["c"]
                m = m - Manifold.cylinder(HJ, t["rho"] + S.G + 0.05, t["rho"] + S.G + 0.05, 64).translate([c[0], c[1], HJ - 1.0])
        sopra = seg2d[i].offset(-0.0, R)
        for t in snodi:
            if t["padre"] == i: sopra = sopra + cerchio(t["rho"] - 0.2, t["c"])
            if t["figlio"] == i: sopra = sopra - cerchio(t["rho"] + S.G + 0.3, t["c"])
        alto = estrudi(sopra, h_tot, HJ - 0.01) ^ T
        out.append((m ^ T) + alto)
    return out

# ----------------------------------------------------------------- SERPENTE TONDO
def serpente_tondo():
    xs = np.arange(-98, 104, 1.0)
    def w_of(x):
        if x < -66:                                     # testa triangolare: muso stretto, guance larghe
            t = (x + 98) / 24.0
            return 3.5 + 9.5 * min(t, 1.0) ** 0.8 if x < -74 else 13.0 - (x + 74) / 8.0 * 5.6
        if x < 82: return 7.4 - 1.9 * (x + 66) / 148
        return max(5.5 * (1 - (x - 82) / 22) ** 0.7, 0.9)
    def h_of(x):
        if x < -66:
            t = (x + 98) / 24.0
            return 6.5 + 8.0 * np.sin(np.clip(t, 0, 1) * np.pi / 2) ** 0.8 if x < -74 else 14.5 - (x + 74) / 8 * 3.3
        return 2 * w_of(x) * 0.78
    ws = [w_of(x) for x in xs]; hs = [h_of(x) for x in xs]
    T = tubo(xs, ws, hs)
    sil = profilo(xs, np.array(ws) + 0.01) + cerchio(0.9, (xs[-1], 0))
    tagli = list(np.arange(-58, 80, 11.6))
    pezzi, snodi = catena_lineare(sil, tagli, rho_max=4.8)
    HJ = 7.0                                            # snodi nella fascia bassa (0-7 mm), corpo tondo sopra
    S_H = S.H; S.H = HJ
    seg, seg2d = catena(pezzi, snodi)
    S.H = S_H
    seg = con_tetto(seg, seg2d, snodi, HJ, T)
    # occhi: fori sui fianchi alti della testa; logo Emozioni in 3D sotto la testa
    occhi = []
    for sy in (1, -1):
        p = np.array([-80.0, sy * 7.8, 9.8]); d = np.array([0.15, sy * 0.75, 0.65])
        seg[0] = seg[0] - foro_occhio(p, d)
        occhi.append((p, d))
    lg = logo_emozioni(16).mirror([1, 0]).translate([-79, 0]) ^ seg2d[0].offset(-3.5, R)
    if lg.area() > 0.01: seg[0] = seg[0] - estrudi(lg, 0.61, -0.01)
    return seg, snodi, occhi

# ----------------------------------------------------------------- HOT DOG TONDO
H_PANE = 8.0
def hotdog_tondo():
    L = 100.0
    xs = np.arange(-L / 2, L / 2 + 0.01, 1.0)
    w_pane = 12.5 * np.clip(1 - (np.abs(xs) / (L / 2)) ** 6, 0, 1) ** 0.25 + 0.6
    T_pane = tubo(xs, w_pane, np.full(len(xs), H_PANE), base=0.62)
    # wurstel: tubo tondo appoggiato sul pane (base piatta a quota H_PANE), più lungo di pochissimo
    xw = np.arange(-L / 2 - 1.5, L / 2 + 1.51, 1.0)
    w_w = 6.6 * np.clip(1 - (np.abs(xw) / (L / 2 + 1.5)) ** 8, 0, 1) ** 0.3 + 0.4
    T_w = tubo(xw, w_w, 2 * w_w * 0.85, base=0.62).translate([0, 0, H_PANE - 0.01])
    # senape: onda sottile sulla cresta del wurstel
    ys = 1.6 * np.sin(np.linspace(0, 7 * np.pi, 140)); xx = np.linspace(-L / 2 + 6, L / 2 - 6, 140)
    from genera_addobbi import tratto
    onda = tratto(list(zip(xx, ys)), [0.9] * len(xx))
    z_cresta = H_PANE + 2 * 6.6 * 0.85 - 1.2                 # il wurstel è spianato in cima: lì poggia la senape
    T_w = T_w ^ Manifold.cube([300, 300, z_cresta]).translate([-150, -150, 0])
    sil = profilo(xs, w_pane)
    tagli = list(np.arange(-38, 40, 12.6))
    pezzi, snodi = catena_lineare(sil, tagli, rho_max=5.2, rloc=17.0)
    S_H, S_A = S.H, S.ANGOLO
    S.H, S.ANGOLO = H_PANE, 10.0
    seg, seg2d = catena(pezzi, snodi)
    S.H = S_H
    seg = [m ^ T_pane for m in seg]
    # le teste degli snodi si fermano 1 mm sotto il wurstel (il padre fa da tetto)
    for t in snodi:
        c = t["c"]
        seg[t["figlio"]] = seg[t["figlio"]] - Manifold.cylinder(H_PANE, t["rho"] + S.G + 0.05, t["rho"] + S.G + 0.05, 64).translate([c[0], c[1], H_PANE - 1.0])
    wurst, senape = [], []
    for i, p2 in enumerate(seg2d):
        corpo = p2.offset(-0.6, R)
        for t in snodi:
            if t["padre"] == i: corpo = corpo + cerchio(t["rho"] - 0.3, t["c"])
            if t["figlio"] == i: corpo = corpo - cerchio(t["rho"] + S.G + 0.3, t["c"])
        # il wurstel sporge oltre il pane alle punte: lì la sagoma del segmento va allungata
        if i == 0: corpo = corpo + CrossSection.square([12, 20]).translate([-L / 2 - 6, -10]) - cerchio(0.1, (-500, 0))
        if i == len(seg2d) - 1: corpo = corpo + CrossSection.square([12, 20]).translate([L / 2 - 6, -10])
        wm = T_w ^ estrudi(corpo, 40, 0)
        wurst.append(wm)
        sn = estrudi(onda ^ corpo.offset(-0.6, R) ^ T_w.slice(z_cresta - 0.05).offset(-0.3, R), 0.8, z_cresta - 0.01)
        senape.append(sn)
    lg = logo_2d(44).mirror([1, 0])
    for i, p2 in enumerate(seg2d):
        pz = lg ^ p2.offset(-2.5, R)
        if pz.area() > 0.01: seg[i] = seg[i] - estrudi(pz, 0.61, -0.01)
    return seg, snodi, wurst, senape, S_A

def main(pose=False):
    COLORI.update({"verde": "#3FA34D", "bianco": "#F4F4F0", "nero": "#202020",
                   "pane": "#D9A04E", "wurstel": "#B4472E", "senape": "#F2C230"})
    # --- serpente
    seg, sn, occhi = serpente_tondo()
    controlla(seg, sn, "serpente tondo")
    corpo = Manifold()
    for m in seg: corpo = corpo + m
    b = corpo.bounding_box(); print(f"   ingombro {b[3]-b[0]:.0f} x {b[4]-b[1]:.0f} x {b[5]-b[2]:.1f} mm, volume {corpo.volume()/1000:.1f} cm3, quota min {b[2]:.2f}")
    ob, on = occhio(3.6, 1.8, 3.0)
    scrivi_3mf(os.path.join(QUI, "stampa", "serpente_tondo.3mf"), [("serpente", [("corpo", "verde", corpo)], (0, 0))])
    scrivi_3mf(os.path.join(QUI, "stampa", "serpente_tondo_occhi.3mf"),
               [(f"occhio_{i}", [("bianco", "bianco", ob), ("nero", "nero", on)], (i * 12 - 6, 0)) for i in range(2)])
    if pose:
        for f in glob.glob(os.path.join(QUI, "parti", "posa_serpentetondo_*.stl")): os.remove(f)
        for pn, fa in (("dritto", lambda k, s: 0.0), ("piegato", lambda k, s: 24.0 * np.sin(k * 0.8))):
            for i, m in enumerate(posa(seg, sn, fa)): salva(m, f"posa_serpentetondo_{pn}_{i:02d}_verde.stl")
            for j, (p, d) in enumerate(occhi):
                d = np.array(d) / np.linalg.norm(d); rz = np.degrees(np.arctan2(d[1], d[0])); ry = np.degrees(np.arccos(d[2]))
                for nm, m in (("bianco", ob), ("nero", on)):
                    salva(m.translate([0, 0, -3.0]).rotate([0, ry, 0]).rotate([0, 0, rz]).translate(list(np.array(p) + d * 1.6)), f"posa_serpentetondo_{pn}_9{j}{nm[0]}_{nm}.stl")
    # --- hot dog
    seg, sn, wu, se, S_A = hotdog_tondo()
    pezzi = [seg[i] + wu[i] + se[i] for i in range(len(seg))]
    controlla(pezzi, sn, f"hot dog tondo (piega +/-{S.ANGOLO:.0f})")
    S.ANGOLO = S_A
    pane = Manifold(); w = Manifold(); s = Manifold()
    for i in range(len(seg)): pane = pane + seg[i]; w = w + wu[i]; s = s + se[i]
    parti = [("pane", pane), ("wurstel", w), ("senape", s)]
    print("   appoggio:", controlla_appoggio("hotdog_tondo", parti) or "ok", "| fasce:", cambi_colore(parti))
    b = (pane + w + s).bounding_box(); print(f"   ingombro {b[3]-b[0]:.0f} x {b[4]-b[1]:.0f} x {b[5]-b[2]:.1f} mm, volume {(pane+w+s).volume()/1000:.1f} cm3")
    scrivi_3mf(os.path.join(QUI, "stampa", "hotdog_tondo.3mf"), [("hotdog", [(c, c, m) for c, m in parti], (0, 0))])
    if pose:
        for f in glob.glob(os.path.join(QUI, "parti", "posa_hotdogtondo_*.stl")): os.remove(f)
        for pn, fa in (("dritto", lambda k, s_: 0.0), ("piegato", lambda k, s_: 9.0 * np.sin(k * 1.1 + 0.6))):
            for nm, lst in (("pane", seg), ("wurstel", wu), ("senape", se)):
                for i, m in enumerate(posa(lst, sn, fa)): salva(m, f"posa_hotdogtondo_{pn}_{nm}{i:02d}_{nm}.stl")

if __name__ == "__main__":
    main(pose=len(sys.argv) > 1 and sys.argv[1] == "pose")
