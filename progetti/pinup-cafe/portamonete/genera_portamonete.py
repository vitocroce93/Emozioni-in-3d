#!/usr/bin/env python3
"""Portamonete da banco: 6 canali, uno per moneta (2 €, 1 €, 50, 20, 10, 5 cent).
Le monete stanno in piedi, in fila come in un rotolino. Ogni canale ha il fondo tondo largo
quanto la sua moneta e alto in modo che ogni moneta sporga di SPORGE mm: si prendono con due dita.
Davanti una fascia con il valore di ogni canale (secondo colore, a filo). Sotto il cuore Emozioni in 3D.

    python3 genera_portamonete.py [--lungo 180] [--colore nero] [--scritte bianco]
Esce: stampa/portamonete.3mf (corpo + scritte, due colori AMS), parti/*.stl e parti/scena*.json per le immagini.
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

# moneta: (scritta, diametro, spessore) in mm, misure ufficiali dell'euro
MONETE = [("2€", 25.75, 2.20), ("1€", 23.25, 2.33), ("50c", 24.25, 2.38),
          ("20c", 22.25, 2.14), ("10c", 19.75, 1.93), ("5c", 21.25, 1.67)]
GIOCO = 1.6          # in più sul diametro del canale
PARETE = 2.4         # tra un canale e l'altro e ai lati
FONDO = 2.0          # sotto il canale più profondo
SPORGE = 9.0         # quanto esce ogni moneta dal bordo
FASCIA = 18.0        # fascia davanti con le scritte
RETRO = 3.0          # parete dietro
INLAY = 0.6          # profondità delle scritte (a filo, secondo colore)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lungo", type=float, default=180.0, help="lunghezza utile dei canali (mm)")
    ap.add_argument("--colore", default="nero"); ap.add_argument("--scritte", default="bianco")
    a = ap.parse_args()
    larg = [d + GIOCO for _, d, _ in MONETE]
    W = sum(larg) + PARETE * (len(MONETE) + 1)
    L = FASCIA + a.lungo + RETRO
    Hc = FONDO + max(d for _, d, _ in MONETE) - SPORGE + GIOCO / 2     # altezza del corpo
    pianta = \
        CrossSection.square([W - 12, L - 12]).translate([6, 6]).offset(6, R)
    corpo = Manifold.extrude(pianta, Hc)
    canali, centri = [], []
    x = PARETE
    for (lab, d, t), w in zip(MONETE, larg):
        r = w / 2; xc = x + r; centri.append(xc)
        zb = Hc - (d + GIOCO / 2 - SPORGE)                 # fondo del canale: la moneta sporge SPORGE
        cil = Manifold.cylinder(a.lungo, r, r, 96).rotate([-90, 0, 0]).translate([xc, FASCIA, zb + r])
        box = Manifold.cube([w, a.lungo, Hc]).translate([x, FASCIA, zb + r])
        canali += [cil, box]
        x += w + PARETE
    corpo = corpo - Manifold.batch_boolean(canali, OpType.Add)
    # scritte nella fascia, a filo
    scritte = []
    for (lab, d, t), w, xc in zip(MONETE, larg, centri):
        cs = testo_2d(lab, FONT, w - 3.0, 9.0).translate([xc, FASCIA / 2])
        scritte.append(Manifold.extrude(cs, INLAY).translate([0, 0, Hc - INLAY]))
    scr = Manifold.batch_boolean(scritte, OpType.Add)
    corpo = corpo - scr
    # sotto: il cuore, specchiato, inciso 1 mm
    lg = logo_emozioni(40.0).mirror([1, 0]).translate([W / 2, L / 2])
    corpo = corpo - Manifold.extrude(lg, 1.01).translate([0, 0, -0.01])

    os.makedirs(os.path.join(QUI, "parti"), exist_ok=True); os.makedirs(os.path.join(QUI, "stampa"), exist_ok=True)
    centra = lambda m: m.translate([-W / 2, -L / 2, 0])
    fc, fs = os.path.join(QUI, "parti", "corpo.stl"), os.path.join(QUI, "parti", "scritte.stl")
    salva_stl(centra(corpo), fc); salva_stl(centra(scr), fs)
    scrivi_3mf(os.path.join(QUI, "stampa", "portamonete.3mf"),
               [("portamonete", [("corpo", a.colore, centra(corpo)), ("scritte", a.scritte, centra(scr))], (128, 128))])
    # monete per le immagini: qualche fila in ogni canale, in piedi, leggermente inclinate
    monete = {"oro": [], "argento": [], "rame": []}
    piene = [0.55, 0.35, 0.45, 0.6, 0.3, 0.5]
    for (lab, d, t), w, xc, p in zip(MONETE, larg, centri, piene):
        zb = Hc - (d + GIOCO / 2 - SPORGE)
        n = int(a.lungo * p / (t + 0.15))
        for i in range(n):
            y = a.lungo + FASCIA - 1.5 - i * (t + 0.15)
            c = Manifold.cylinder(t, d / 2, d / 2, 64).rotate([90, 0, 0]).rotate([-8, 0, 0]).translate([xc, y, zb + d / 2])
            if lab == "2€":
                monete["argento"].append(c - Manifold.cylinder(t + 1, 9.3, 9.3, 48).rotate([90, 0, 0]).rotate([-8, 0, 0]).translate([xc, y + 0.5, zb + d / 2]))
                monete["oro"].append(Manifold.cylinder(t, 9.25, 9.25, 48).rotate([90, 0, 0]).rotate([-8, 0, 0]).translate([xc, y, zb + d / 2]))
            elif lab == "1€":
                monete["oro"].append(c - Manifold.cylinder(t + 1, 8.3, 8.3, 48).rotate([90, 0, 0]).rotate([-8, 0, 0]).translate([xc, y + 0.5, zb + d / 2]))
                monete["argento"].append(Manifold.cylinder(t, 8.25, 8.25, 48).rotate([90, 0, 0]).rotate([-8, 0, 0]).translate([xc, y, zb + d / 2]))
            elif lab == "5c":
                monete["rame"].append(c)
            else:
                monete["oro"].append(c)
    col = {"oro": "#C9A23A", "argento": "#B9BCBE", "rame": "#B0643A"}
    scena = [{"stl": fc, "colore": COLORI[a.colore]}, {"stl": fs, "colore": COLORI[a.scritte]}]
    json.dump(scena, open(os.path.join(QUI, "parti", "scena_vuoto.json"), "w"))
    for k, v in monete.items():
        f = os.path.join(QUI, "parti", f"monete_{k}.stl"); salva_stl(centra(Manifold.batch_boolean(v, OpType.Add)), f)
        scena.append({"stl": f, "colore": col[k], "metallo": True})
    json.dump(scena, open(os.path.join(QUI, "parti", "scena.json"), "w"))
    g = (corpo.volume() + scr.volume()) / 1000 * 1.24
    print(f"portamonete {W:.0f} x {L:.0f} x {Hc:.1f} mm | ~{g * 0.45:.0f} g PLA (con 4 pareti e 15%), pieno {g:.0f} g")
    for (lab, d, t), w in zip(MONETE, larg):
        n = int(a.lungo / t); v = {"2€": 2, "1€": 1, "50c": .5, "20c": .2, "10c": .1, "5c": .05}[lab]
        print(f"  {lab:>4}: canale {w:.1f} mm, ~{n} monete = {n * v:.2f} €")

if __name__ == "__main__":
    main()
