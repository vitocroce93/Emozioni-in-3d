#!/usr/bin/env python3
"""
PIN-UP Cafe - targhette da tavolo: logo, QR del menù, «MENÙ» in verticale e «TAVOLO n».

Targhetta 74 × 100 × 2,4 mm, piatta, con il bordo superiore smussato: si attacca
al tavolo con biadesivo (tipo 3M VHB). Si stampa con la faccia in su; i colori
sono intarsiati negli ultimi 0,6 mm (3 strati), quindi la superficie è liscia
e si pulisce con un panno.

Uso: python3 genera_targhette.py --tavoli 12            -> tavoli da 1 a 12
     python3 genera_targhette.py --numeri 1-8,10,12A      -> numeri a scelta
     --fondo bianco|argento   (argento: fondo grigio chiaro e tutto il resto nero)
Uscita: stampa/targhette_piatto_<k>.3mf (6 per piatto), parti/scena_<n>.json
"""
import argparse, json, os
from manifold3d import Manifold, CrossSection, JoinType, OpType
from genera_segnatavolo import (URL, COLORI, FONT, testo_2d, qr_2d, logo_strati, rett_tondo,
                                scrivi_3mf, salva_stl, QUI)
R = JoinType.Round
L, H, T, SMUSSO, INTARSIO = 74.0, 100.0, 2.4, 0.8, 0.6
QR_LATO, QR_X, QR_Y = 46.0, -10.0, -9.0          # centro del QR (targhetta centrata in 0,0)
COLORI.update({"argento": "#C9CCCF"})

def numeri(s):
    out = []
    for p in s.split(","):
        p = p.strip()
        if "-" in p:
            a, b = p.split("-"); out += [str(i) for i in range(int(a), int(b) + 1)]
        elif p:
            out.append(p)
    return out

def targhetta(n, url, fondo):
    sag = rett_tondo(L, H, 6)
    corpo = Manifold.extrude(sag, T - SMUSSO) + (Manifold.extrude(sag, 0.01).translate([0, 0, T - SMUSSO - 0.01]) +
                                                 Manifold.extrude(sag.offset(-SMUSSO, R), 0.01).translate([0, 0, T - 0.01])).hull()
    scuro = "nero"; testo = "blu" if fondo == "bianco" else "nero"
    col = {"nero": CrossSection(), "blu": CrossSection(), "grigio": CrossSection()}
    qr = qr_2d(url, QR_LATO)[0]
    col[scuro] += qr.translate([QR_X, QR_Y])
    logo, lh = logo_strati(56)
    for c, cs in logo.items():
        col[c if fondo == "bianco" else "nero"] += cs.translate([0, H / 2 - 5 - lh / 2])
    xc = QR_X + QR_LATO / 2 + 10.5                     # colonna a destra del QR
    col[testo] += testo_2d("MENÙ", FONT, QR_LATO - 2, 10.5).rotate(90).translate([xc, QR_Y])
    col[testo] += CrossSection.square([0.8, QR_LATO]).translate([QR_X + QR_LATO / 2 + 3.2, QR_Y - QR_LATO / 2])
    col[testo] += testo_2d(f"TAVOLO {n}", FONT, L - 12, 9).translate([0, QR_Y - QR_LATO / 2 - 9.5])
    parti = []
    for c, cs in col.items():
        cs = cs ^ sag.offset(-SMUSSO - 1, R)
        if not cs.is_empty():
            parti.append((c, c, Manifold.extrude(cs, INTARSIO).translate([0, 0, T - INTARSIO])))
    resto = Manifold.batch_boolean([p[2] for p in parti], OpType.Add)
    parti = [("targhetta", "bianco" if fondo == "bianco" else "argento", corpo - resto)] + parti
    for i in range(len(parti)):
        for j in range(i + 1, len(parti)):
            assert (parti[i][2] ^ parti[j][2]).volume() < 0.05
    assert len([q for q in Manifold.batch_boolean([p[2] for p in parti], OpType.Add).decompose() if q.volume() > 0.5]) == 1
    return parti

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tavoli", type=int, default=12); ap.add_argument("--numeri", default="")
    ap.add_argument("--url", default=URL); ap.add_argument("--fondo", default="bianco", choices=["bianco", "argento"])
    a = ap.parse_args()
    lista = numeri(a.numeri) if a.numeri else [str(i) for i in range(1, a.tavoli + 1)]
    os.makedirs(os.path.join(QUI, "parti"), exist_ok=True); os.makedirs(os.path.join(QUI, "stampa"), exist_ok=True)
    PER_PIATTO, passo_x, passo_y = 6, L + 8, H + 8      # 3 × 2 sul piatto da 256 mm
    for k in range(0, len(lista), PER_PIATTO):
        oggetti = []
        for i, n in enumerate(lista[k:k + PER_PIATTO]):
            parti = targhetta(n, a.url, a.fondo)
            oggetti.append((f"tavolo_{n}", [(p, c, m.translate([L / 2, H / 2, 0])) for p, c, m in parti],
                            ((i % 3) * passo_x, (i // 3) * passo_y)))
            scena = []
            for p, c, m in parti:
                f = os.path.join(QUI, "parti", f"tavolo_{n}_{p}.stl"); salva_stl(m, f)
                scena.append({"stl": f, "colore": COLORI[c]})
            json.dump(scena, open(os.path.join(QUI, "parti", f"scena_{n}.json"), "w"))
        f = os.path.join(QUI, "stampa", f"targhette_{a.fondo}_piatto_{k // PER_PIATTO + 1}.3mf")
        scrivi_3mf(f, oggetti); print("scritto", os.path.relpath(f, QUI), "tavoli", lista[k:k + PER_PIATTO])

if __name__ == "__main__":
    main()
