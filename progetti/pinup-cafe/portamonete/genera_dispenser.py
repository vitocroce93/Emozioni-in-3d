#!/usr/bin/env python3
"""Portamonete tondo da cameriere / fattorino: 6 tubi verticali (2 €, 1 €, 50, 20, 10, 5 cent) in cerchio.
Le monete si caricano dall'alto. Sotto ogni tubo:
  - una FESSURA nella parete esterna, alta poco più di UNA moneta di quel tipo (ne esce una sola);
  - una TACCA nel fondo per il pollice: si spinge la moneta di sotto verso l'esterno e si sfila.
Il valore è scritto sulla parete sopra ogni fessura (secondo colore, a filo). Sotto il cuore Emozioni in 3D.

    python3 genera_dispenser.py [--alto 95] [--colore rosso] [--scritte bianco]
"""
import argparse, json, os, sys
import numpy as np
from manifold3d import Manifold, CrossSection, JoinType, OpType, set_circular_segments
QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, "..", "..", "emozioni-in-3d", "primo-compleanno"))
from genera import scrivi_3mf, COLORI, salva_stl, testo_2d   # noqa: E402
from marchio import logo_emozioni                              # noqa: E402
set_circular_segments(96)
R = JoinType.Round
FONT = os.path.join(QUI, "..", "..", "emozioni-in-3d", "primo-compleanno", "font", "Fredoka-SemiBold.woff")
COLORI.update({"nero": "#1C1C1C", "bianco": "#F4F4F0", "rosso": "#C8202F"})

MONETE = [("2€", 25.75, 2.20), ("1€", 23.25, 2.33), ("50c", 24.25, 2.38),
          ("20c", 22.25, 2.14), ("10c", 19.75, 1.93), ("5c", 21.25, 1.67)]
GIOCO = 1.2        # in più sul diametro del tubo
PARETE = 2.4       # parete esterna davanti ai tubi
FRA = 1.8          # parete minima tra due tubi
FONDO = 2.4        # spessore del fondo
FESSURA = 0.55     # la fessura è alta spessore moneta + questo (sempre meno di 2 monete)
POLLICE = 13.0     # larghezza della tacca per il pollice
INLAY = 0.6

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--alto", type=float, default=95.0)
    ap.add_argument("--colore", default="rosso"); ap.add_argument("--scritte", default="bianco")
    a = ap.parse_args()
    r = [(d + GIOCO) / 2 for _, d, _ in MONETE]
    n = len(MONETE)
    # raggio del cerchio dei centri: i tubi vicini devono stare a FRA l'uno dall'altro
    Rc = max((r[i] + r[(i + 1) % n] + FRA) / (2 * np.sin(np.pi / n)) for i in range(n))
    Rb = Rc + max(r) + PARETE
    H = a.alto
    corpo = Manifold.cylinder(H, Rb, Rb, 192)
    # smusso in basso e in alto (più piacevole in mano)
    sm = 1.2
    corpo = corpo - (Manifold.cylinder(sm, Rb + 1, Rb + 1, 192) - Manifold.cylinder(sm, Rb - sm, Rb + 0.01, 192))
    corpo = corpo - (Manifold.cylinder(sm, Rb + 1, Rb + 1, 192) - Manifold.cylinder(sm, Rb + 0.01, Rb - sm, 192)).translate([0, 0, H - sm])
    vuoti, scritte, info = [], [], []
    for i, ((lab, d, t), ri) in enumerate(zip(MONETE, r)):
        ang = 90 - i * 360 / n                       # 2 € davanti, poi in senso orario
        # tubo; il fondo del tubo è a FONDO, la tacca del pollice taglia il fondo
        tubo = Manifold.cylinder(H, ri, ri, 96).translate([Rc, 0, FONDO])
        h_f = t + FESSURA
        fess = Manifold.cube([Rb, d + 0.8, h_f]).translate([Rc, -(d + 0.8) / 2, FONDO])
        # tacca per il pollice: dal centro del tubo (un po' prima) fino al bordo, attraverso il fondo
        tac = (Manifold.cube([Rb, POLLICE, FONDO + 0.02]).translate([Rc - ri * 0.35, -POLLICE / 2, -0.01])
               + Manifold.cylinder(FONDO + 0.02, POLLICE / 2, POLLICE / 2, 48).translate([Rc - ri * 0.35, 0, -0.01]))
        # imbocco svasato in alto: le monete si infilano più facilmente
        imb = Manifold.cylinder(2.0, ri, ri + 1.6, 96).translate([Rc, 0, H - 2.0 + 0.01])
        vuoti.append((tubo + fess + tac + imb).rotate([0, 0, ang]))
        # scritta sulla parete sopra la fessura, a filo (secondo colore)
        cs = testo_2d(lab, FONT, 14.0, 7.5)
        pr = Manifold.extrude(cs, 30).rotate([90, 0, 90]).translate([Rb - 3, 0, FONDO + h_f + 9])   # prisma verso +X
        guscio = Manifold.cylinder(H, Rb, Rb, 192) - Manifold.cylinder(H, Rb - INLAY, Rb - INLAY, 192)
        scritte.append((pr ^ guscio).rotate([0, 0, ang]))
        info.append((lab, d, t, h_f, int((H - FONDO) / t)))
    corpo = corpo - Manifold.batch_boolean(vuoti, OpType.Add)
    scr = Manifold.batch_boolean(scritte, OpType.Add)
    corpo = corpo - scr
    # vuoto centrale aperto sotto e CHIUSO sopra: alleggerisce, ma da sopra non sembra un settimo tubo
    rc_in = Rc - max(r) - FRA
    if rc_in > 4:
        corpo = corpo - Manifold.cylinder(H - 3.0 + 1, rc_in, rc_in, 64).translate([0, 0, -1])
    # cuore sotto, tra le tacche (piccolo: il fondo è pieno di aperture) -- solo se c'è posto pieno
    os.makedirs(os.path.join(QUI, "parti"), exist_ok=True); os.makedirs(os.path.join(QUI, "stampa"), exist_ok=True)
    fc, fs = os.path.join(QUI, "parti", "disp_corpo.stl"), os.path.join(QUI, "parti", "disp_scritte.stl")
    salva_stl(corpo, fc); salva_stl(scr, fs)
    scrivi_3mf(os.path.join(QUI, "stampa", "portamonete_tondo.3mf"),
               [("portamonete_tondo", [("corpo", a.colore, corpo), ("scritte", a.scritte, scr)], (128, 128))])
    # monete per le immagini: pile nei tubi, una moneta mezza sfilata dalla fessura del 2 €
    col = {"oro": "#C9A23A", "argento": "#B9BCBE", "rame": "#B0643A"}
    mon = {k: [] for k in col}
    piene = [0.7, 0.5, 0.6, 0.8, 0.45, 0.65]
    for i, ((lab, d, t), ri, p) in enumerate(zip(MONETE, r, piene)):
        ang = 90 - i * 360 / n
        k = "rame" if lab == "5c" else ("argento" if lab == "2€" else "oro")
        m = int((H - FONDO) * p / t)
        pila = Manifold.cylinder(m * t, d / 2, d / 2, 64).translate([Rc, 0, FONDO])
        if i == 0:   # la moneta di sotto mezza fuori
            pila = Manifold.cylinder((m - 1) * t, d / 2, d / 2, 64).translate([Rc, 0, FONDO + t]) + \
                   Manifold.cylinder(t, d / 2, d / 2, 64).translate([Rc + d * 0.55, 0, FONDO])
        mon[k].append(pila.rotate([0, 0, ang]))
    scena = [{"stl": fc, "colore": COLORI[a.colore]}, {"stl": fs, "colore": COLORI[a.scritte]}]
    json.dump(scena, open(os.path.join(QUI, "parti", "disp_vuoto.json"), "w"))
    for k, v in mon.items():
        f = os.path.join(QUI, "parti", f"disp_monete_{k}.stl"); salva_stl(Manifold.batch_boolean(v, OpType.Add), f)
        scena.append({"stl": f, "colore": col[k], "metallo": True})
    json.dump(scena, open(os.path.join(QUI, "parti", "disp_scena.json"), "w"))
    g = (corpo.volume() + scr.volume()) / 1000 * 1.24
    print(f"portamonete tondo Ø {2 * Rb:.0f} x {H:.0f} mm | tubi sul cerchio R {Rc:.1f}, foro centrale Ø {2 * rc_in:.1f} | ~{g * 0.6:.0f} g (pieno {g:.0f} g)")
    v = {"2€": 2, "1€": 1, "50c": .5, "20c": .2, "10c": .1, "5c": .05}
    for lab, d, t, h_f, c in info:
        print(f"  {lab:>4}: tubo Ø {d + GIOCO:.1f}, fessura alta {h_f:.2f} mm, ~{c} monete = {c * v[lab]:.2f} €")

if __name__ == "__main__":
    main()
