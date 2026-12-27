#!/usr/bin/env python3
"""Portamonete rettangolare per le consegne con il SumUp Solo in piedi al centro.

- Al centro una TASCA verticale per il SumUp Solo (si infila da sopra); il fondo della tasca è rialzato
  (FERMO) così il SumUp sporge e si prende con due dita; ai due lati corti della tasca due TACCHE per le dita.
- Davanti 3 tubi (2 €, 1 €, 50 c), dietro 3 tubi (20, 10, 5 c): si caricano da sopra, sotto ogni tubo una
  FESSURA alta una sola moneta sulla parete esterna e una TACCA per il pollice nel fondo.
- Il valore è scritto SOPRA, accanto a ogni tubo (secondo colore solo negli ultimi 3 strati). Sotto il cuore.

    python3 genera_portamonete_sumup.py [--sumup 83x83x17.6] [--gioco 0.7] [--alto 75] [--sporge 28]
Misure del SumUp Solo dal manuale (83 x 83 x 17,6 mm): VERIFICARLE col calibro e passarle con --sumup.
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

DAVANTI = [("2€", 25.75, 2.20), ("1€", 23.25, 2.33), ("50c", 24.25, 2.38)]
DIETRO = [("20c", 22.25, 2.14), ("10c", 19.75, 1.93), ("5c", 21.25, 1.67)]
G_TUBO = 1.2       # in più sul diametro del tubo
PARETE = 2.4       # pareti esterne sui lati corti
FASCIA = 8.5       # parete davanti e dietro: sopra ci sono i valori delle monete
FRA = 1.8          # pareti interne minime
FONDO = 2.4
FESSURA = 0.55     # fessura = spessore moneta + questo
POLLICE = 13.0
INLAY = 0.6
SPIGOLO = 5.0      # raggio degli angoli del blocco

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sumup", default="83x83x17.6", help="larghezza x altezza x spessore del SumUp (mm)")
    ap.add_argument("--gioco", type=float, default=0.7, help="gioco per lato nella tasca")
    ap.add_argument("--alto", type=float, default=75.0, help="altezza del blocco")
    ap.add_argument("--sporge", type=float, default=28.0, help="quanto esce il SumUp dal bordo")
    ap.add_argument("--colore", default="rosso"); ap.add_argument("--scritte", default="bianco")
    a = ap.parse_args()
    sw, sh, st = map(float, a.sumup.lower().split("x"))
    TX, TY = sw + 2 * a.gioco, st + 2 * a.gioco            # tasca
    H = a.alto
    z_fermo = H + a.sporge - sh                              # fondo della tasca
    assert z_fermo >= FONDO, "il SumUp non sporge abbastanza: aumenta --alto o riduci --sporge"
    rmax = max(d + G_TUBO for _, d, _ in DAVANTI + DIETRO) / 2
    Y = TY + 2 * (FRA + 2 * rmax + FASCIA)
    righe = []
    for fila in (DAVANTI, DIETRO):
        righe.append(sum(d + G_TUBO for _, d, _ in fila) + FRA * (len(fila) - 1))
    X = max(TX + 2 * PARETE, max(righe) + 2 * PARETE)
    pianta = CrossSection.square([X - 2 * SPIGOLO, Y - 2 * SPIGOLO]).translate([-X / 2 + SPIGOLO, -Y / 2 + SPIGOLO]).offset(SPIGOLO, R)
    corpo = Manifold.extrude(pianta, H)
    vuoti, scritte, tubi_info = [], [], []
    for fila, verso in ((DAVANTI, -1), (DIETRO, +1)):
        larg = [d + G_TUBO for _, d, _ in fila]
        spazio = (X - 2 * PARETE - sum(larg)) / (len(fila) + 1)     # tubi distribuiti sulla larghezza
        x = -X / 2 + PARETE + spazio
        for (lab, d, t), w in zip(fila, larg):
            r = w / 2; xc = x + r; x += w + spazio
            yc = verso * (Y / 2 - FASCIA - r)                         # tubo appoggiato alla fascia esterna
            tubo = Manifold.cylinder(H, r, r, 96).translate([xc, yc, FONDO])
            h_f = t + FESSURA
            y0, y1 = sorted([yc, verso * (Y / 2 + 1)])
            fess = Manifold.cube([d + 0.8, y1 - y0, h_f]).translate([xc - (d + 0.8) / 2, y0, FONDO])
            ys = yc - verso * r * 0.35                                # tacca pollice: da un po' prima del centro al bordo
            y0, y1 = sorted([ys, verso * (Y / 2 + 1)])
            tac = Manifold.cube([POLLICE, y1 - y0, FONDO + 0.02]).translate([xc - POLLICE / 2, y0, -0.01]) + \
                  Manifold.cylinder(FONDO + 0.02, POLLICE / 2, POLLICE / 2, 48).translate([xc, ys, -0.01])
            imb = Manifold.cylinder(2.0, r, r + 1.6, 96).translate([xc, yc, H - 2.0 + 0.01])
            vuoti += [tubo, fess, tac, imb]
            # valore SOPRA, sulla fascia tra il tubo e il bordo: il secondo colore è solo negli ultimi strati
            libero = FASCIA - 1.6                                    # tolto l'imbocco svasato
            cs = testo_2d(lab, FONT, min(w - 2, 18.0), libero - 1.4)
            if verso > 0:
                cs = cs.rotate(180)                                  # quelli dietro si leggono da dietro
            yt = verso * (Y / 2 - libero / 2 - 0.2)
            scritte.append(Manifold.extrude(cs, INLAY + 0.01).translate([xc, yt, H - INLAY]))
            tubi_info.append((lab, d, t, h_f, int((H - FONDO) / t)))
    # tasca del SumUp + fermo sotto + tacche per le dita sui lati corti
    tasca = Manifold.cube([TX, TY, H]).translate([-TX / 2, -TY / 2, z_fermo])
    prof_tacca = min(35.0, H - z_fermo - 5)
    tacca = (Manifold.cube([X + 2, TY, prof_tacca]).translate([-X / 2 - 1, -TY / 2, H - prof_tacca + 11])
             + Manifold.cylinder(X + 2, TY / 2, TY / 2, 64).rotate([0, 90, 0]).translate([-X / 2 - 1, 0, H - prof_tacca + 11]))
    vuoti += [tasca, tacca]
    corpo = corpo - Manifold.batch_boolean(vuoti, OpType.Add)
    scr = Manifold.batch_boolean(scritte, OpType.Add)
    corpo = corpo - scr
    # cuore sotto, nella zona piena sotto la tasca
    lg = logo_emozioni(min(TY - 3, 30.0)).mirror([1, 0])
    corpo = corpo - Manifold.extrude(lg, 1.01).translate([0, 0, -0.01])

    os.makedirs(os.path.join(QUI, "parti"), exist_ok=True); os.makedirs(os.path.join(QUI, "stampa"), exist_ok=True)
    fc, fs = os.path.join(QUI, "parti", "su_corpo.stl"), os.path.join(QUI, "parti", "su_scritte.stl")
    salva_stl(corpo, fc); salva_stl(scr, fs)
    scrivi_3mf(os.path.join(QUI, "stampa", "portamonete_sumup.3mf"),
               [("portamonete_sumup", [("corpo", a.colore, corpo), ("scritte", a.scritte, scr)], (128, 128))])
    # per le immagini: il SumUp (bianco con schermo scuro) e le pile di monete
    su = Manifold.cube([sw, st, sh]).translate([-sw / 2, -st / 2, z_fermo])
    schermo = Manifold.cube([sw - 12, 0.4, sh - 30]).translate([-(sw - 12) / 2, -st / 2 - 0.3, z_fermo + 22])
    col = {"oro": "#C9A23A", "argento": "#B9BCBE", "rame": "#B0643A"}
    mon = {k: [] for k in col}
    for fila, verso in ((DAVANTI, -1), (DIETRO, +1)):
        larg = [d + G_TUBO for _, d, _ in fila]
        spazio = (X - 2 * PARETE - sum(larg)) / (len(fila) + 1); x = -X / 2 + PARETE + spazio
        for (lab, d, t), w in zip(fila, larg):
            r = w / 2; xc = x + r; x += w + spazio; yc = verso * (Y / 2 - FASCIA - r)
            k = "rame" if lab == "5c" else ("argento" if lab == "2€" else "oro")
            m = int((H - FONDO) * 0.6 / t)
            mon[k].append(Manifold.cylinder(m * t, d / 2, d / 2, 64).translate([xc, yc, FONDO]))
    scena = [{"stl": fc, "colore": COLORI[a.colore]}, {"stl": fs, "colore": COLORI[a.scritte]}]
    json.dump(scena, open(os.path.join(QUI, "parti", "su_vuoto.json"), "w"))
    for nome, m, c in (("su_sumup", su - schermo, "#EDEDEA"), ("su_schermo", schermo, "#2A2E33")):
        f = os.path.join(QUI, "parti", f"{nome}.stl"); salva_stl(m, f); scena.append({"stl": f, "colore": c})
    for k, v in mon.items():
        f = os.path.join(QUI, "parti", f"su_monete_{k}.stl"); salva_stl(Manifold.batch_boolean(v, OpType.Add), f)
        scena.append({"stl": f, "colore": col[k], "metallo": True})
    json.dump(scena, open(os.path.join(QUI, "parti", "su_scena.json"), "w"))
    g = (corpo.volume() + scr.volume()) / 1000 * 1.24
    print(f"portamonete SumUp {X:.0f} x {Y:.0f} x {H:.0f} mm | tasca {TX:.1f} x {TY:.1f}, fermo a {z_fermo:.0f} mm, il SumUp sporge {a.sporge:.0f} mm | ~{g * 0.55:.0f} g (pieno {g:.0f} g)")
    v = {"2€": 2, "1€": 1, "50c": .5, "20c": .2, "10c": .1, "5c": .05}
    tot = 0
    for lab, d, t, h_f, c in tubi_info:
        tot += c * v[lab]; print(f"  {lab:>4}: tubo Ø {d + G_TUBO:.1f}, fessura {h_f:.2f} mm, ~{c} monete = {c * v[lab]:.2f} €")
    print(f"  totale ~{tot:.0f} €")

if __name__ == "__main__":
    main()
