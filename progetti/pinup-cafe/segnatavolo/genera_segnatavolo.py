#!/usr/bin/env python3
"""
PIN-UP Cafe - segnatavolo con il QR del menù online.

Due pezzi, tutti e due stampati in piano, senza supporti:
  targa  90 × 135 × 3,2 mm, bianca. Logo (blu e grigio), scritte (blu) e QR (nero)
         sono intarsiati negli ultimi 0,6 mm: la superficie resta liscia e il
         cambio colore riguarda solo gli ultimi 3 strati.
  base   100 × 38 × 14 mm, con una fessura inclinata di 10° dove si infila la targa.

Uso: python3 genera_segnatavolo.py [--url URL] [--titolo "MENÙ"] [--sotto "inquadra il codice"]
  -> stampa/segnatavolo.3mf, parti/*.stl, parti/scena.json
"""
import argparse, json, os, sys
import numpy as np, cv2, segno
from manifold3d import Manifold, CrossSection, FillRule, JoinType, OpType, set_circular_segments

QUI = os.path.dirname(os.path.abspath(__file__))
LOGHI = os.path.join(QUI, "..", "loghi")
COMP = os.path.join(QUI, "..", "..", "emozioni-in-3d", "primo-compleanno")
sys.path.insert(0, COMP)
from genera import testo_2d, scrivi_3mf, COLORI, salva_stl   # noqa: E402
FONT = os.path.join(COMP, "font", "Fredoka-SemiBold.woff")
set_circular_segments(64)
R = JoinType.Round

URL = "https://claude.ai/artifact/SJSsMWBiregUW4EL1jYw1n"
COLORI.update({"bianco": "#F4F4F0", "nero": "#1E1E1E", "blu": "#2A5070", "grigio": "#62665F"})

L, H, T = 90.0, 135.0, 3.2       # targa
INTARSIO = 0.6                   # profondità dei colori
QR_LATO = 60.0                   # lato del QR (senza margine bianco)
QR_Y = 14.0                      # bordo basso del QR
BL, BP, BH = 100.0, 38.0, 14.0   # base
FESSURA_PROF, GIOCO, INCLINA = 9.0, 0.2, 10.0

def rett_tondo(l, h, r):
    return CrossSection.square([l - 2 * r, h - 2 * r], center=True).offset(r, R)

def logo_strati(larghezza):
    info = json.load(open(os.path.join(LOGHI, "logo_lungo.json")))
    px, W, Hh = info["mm_per_px"], info["px_w"], info["px_h"]
    s = larghezza / info["width_mm"]
    out = {}
    for col in info["layers"]:
        m = (cv2.imread(os.path.join(LOGHI, f"logo_lungo_{col}.png"), 0) > 127).astype(np.uint8)
        cnts, _ = cv2.findContours(m, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
        polys = [np.column_stack([(c[:, 0] + 0.5 - W / 2) * px, (Hh / 2 - c[:, 1] - 0.5) * px])
                 for c in (cv2.approxPolyDP(c, 0.6, True).reshape(-1, 2).astype(float) for c in cnts) if len(c) >= 3]
        out[col] = CrossSection(polys, FillRule.EvenOdd).scale([s, s])
    return out, info["height_mm"] * s

def qr_2d(url, lato):
    q = segno.make(url, error="m", boost_error=True)
    mat = np.array([list(r) for r in q.matrix], bool)      # senza margine
    n = mat.shape[0]; mod = lato / n
    quadri = []
    for i in range(n):                                     # una striscia per ogni tratto nero di una riga
        j = 0
        while j < n:
            if mat[i, j]:
                k = j
                while k < n and mat[i, k]:
                    k += 1
                x0, x1 = j * mod - lato / 2, k * mod - lato / 2
                y1 = lato / 2 - i * mod; y0 = y1 - mod
                quadri.append(np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]]))
                j = k
            else:
                j += 1
    return CrossSection(quadri, FillRule.Positive), n, mod, q.version, q.error

def targa(url, titolo, sotto):
    sag = rett_tondo(L, H, 7).translate([0, H / 2])
    colori = {"nero": CrossSection(), "blu": CrossSection(), "grigio": CrossSection()}
    qr, n, mod, ver, err = qr_2d(url, QR_LATO)
    colori["nero"] += qr.translate([0, QR_Y + QR_LATO / 2])
    logo, lh = logo_strati(64)
    cy = H - 5 - lh / 2
    for c, cs in logo.items():
        colori[c] += cs.translate([0, cy])
    colori["blu"] += testo_2d(titolo, FONT, 60, 10).translate([0, 93.0])
    colori["blu"] += testo_2d(sotto, FONT, 58, 4.2).translate([0, QR_Y + QR_LATO + 7.5])
    parti = []
    for c, cs in colori.items():
        cs = cs ^ sag.offset(-2, R)
        parti.append((c, c, Manifold.extrude(cs, INTARSIO).translate([0, 0, T - INTARSIO])))
    resto = Manifold.batch_boolean([p[2] for p in parti], OpType.Add)
    corpo = Manifold.extrude(sag, T) - resto
    return [("targa", "bianco", corpo)] + parti, dict(qr_moduli=n, qr_modulo_mm=round(mod, 2), qr_versione=ver, qr_correzione=err)

def in_piedi(m):
    """dalla posizione di stampa (sdraiata, faccia in su) a montata nella base"""
    return m.rotate([90, 0, 0]).rotate([-INCLINA, 0, 0]).translate([0, T / 2, BH - FESSURA_PROF])

def base():
    # bordo superiore smussato di 1,5 mm (a 45°, si stampa senza supporti)
    b = Manifold.extrude(rett_tondo(BL, BP, 9), BH - 1.5) + \
        (Manifold.extrude(rett_tondo(BL, BP, 9), 0.01).translate([0, 0, BH - 1.51]) +
         Manifold.extrude(rett_tondo(BL - 3, BP - 3, 7.5), 0.01).translate([0, 0, BH - 0.01])).hull()
    taglio = Manifold.cube([L + 2 * GIOCO + 0.4, H, T + 2 * GIOCO]).translate([-(L + 2 * GIOCO + 0.4) / 2, -1, -GIOCO])
    return b - in_piedi(taglio)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default=URL); ap.add_argument("--titolo", default="MENÙ")
    ap.add_argument("--sotto", default="inquadra il codice")
    a = ap.parse_args()
    os.makedirs(os.path.join(QUI, "parti"), exist_ok=True); os.makedirs(os.path.join(QUI, "stampa"), exist_ok=True)
    pt, info = targa(a.url, a.titolo, a.sotto)
    for i in range(len(pt)):
        for j in range(i + 1, len(pt)):
            assert (pt[i][2] ^ pt[j][2]).volume() < 0.05, (pt[i][0], pt[j][0])
    tutta = Manifold.batch_boolean([p[2] for p in pt], OpType.Add)
    assert len([q for q in tutta.decompose() if q.volume() > 0.5]) == 1
    bs = base()
    assert (in_piedi(tutta) ^ bs).volume() < 0.05, "la targa tocca la base"
    oggetti = [("targa", [(n, c, m.translate([L / 2, 0, 0])) for n, c, m in pt], (0, 0)),
               ("base", [("base", "blu", bs.translate([BL / 2, BP / 2, 0]))], (L + 10, 0))]
    scrivi_3mf(os.path.join(QUI, "stampa", "segnatavolo.3mf"), oggetti)
    scena = []
    for n, c, m in pt:
        f = os.path.join(QUI, "parti", f"targa_{n}.stl"); salva_stl(in_piedi(m), f); scena.append({"stl": f, "colore": COLORI[c]})
    f = os.path.join(QUI, "parti", "base.stl"); salva_stl(bs, f); scena.append({"stl": f, "colore": COLORI["blu"]})
    json.dump(scena, open(os.path.join(QUI, "parti", "scena.json"), "w"), indent=1)
    print(json.dumps(info), "url:", a.url)

if __name__ == "__main__":
    main()
