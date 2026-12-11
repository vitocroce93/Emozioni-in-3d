#!/usr/bin/env python3
"""Lettere singole «O», «n», «e» da applicare sul fianco della torta (lettering 3 Great Vibes e 5 Cookie).
Ogni lettera: piatta, spessa SPESS, con 2-3 spuntoni dietro da infilare nella torta.
Si stampa con la faccia sul piatto e gli spuntoni in verticale (nessun supporto).
Per ora genera solo le parti per le immagini (STL in parti/), niente 3MF."""
import os, sys, json, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from manifold3d import Manifold, CrossSection, FillRule, JoinType, set_circular_segments
QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, "..", "primo-compleanno"))
from genera import salva_stl   # noqa: E402
set_circular_segments(48)
F = os.environ.get("FONTS", "/tmp/claude-0/s/670722312429/scratchpad/fonts")
FONT = {"great_vibes": f"{F}/great-vibes/package/files/great-vibes-latin-400-normal.woff",
        "cookie": f"{F}/cookie/package/files/cookie-latin-400-normal.woff"}
LETTERE = ["O", "n", "e"]
ALTO, LARGO = 75.0, 50.0   # ogni lettera sta dentro 75 × 50 mm, senza deformarla
SPESS = 4.0            # spessore della lettera
GRASSO = 0.5           # ingrasso del tratto (mm per lato): i tratti sottili del corsivo diventano stampabili
SP_D, SP_PUNTA, SP_L = 4.0, 1.4, 20.0   # spuntone: diametro alla base, in punta, lunghezza
ROSSO = "#B8202A"
TORTA_R = 100.0
PX = 0.05              # mm per pixel della rasterizzazione

def glifo(font, ch, mm_alto_em):
    size = 1200
    f = ImageFont.truetype(font, size); im = Image.new("L", (size * 2, size * 2)); d = ImageDraw.Draw(im)
    d.text((size // 2, size // 2), ch, font=f, fill=255)
    m = np.array(im); cnts, hier = cv2.findContours((m > 127).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    polys = [np.column_stack([c[:, 0, 0], -c[:, 0, 1]]).astype(float) for c in cnts if len(c) >= 3]
    return CrossSection(polys, FillRule.EvenOdd).simplify(0.5)

def lettere(nome):
    font = FONT[nome]
    gl = {ch: glifo(font, ch, 0) for ch in LETTERE}
    out = {}
    for ch, cs in gl.items():
        b = cs.bounds(); k = min((ALTO - 2 * GRASSO) / (b[3] - b[1]), (LARGO - 2 * GRASSO) / (b[2] - b[0]))
        cs = cs.scale([k, k]); b = cs.bounds()
        cs = cs.translate([-(b[0] + b[2]) / 2, -b[1]]).offset(GRASSO, JoinType.Round)
        out[ch] = cs
    return out

def spuntoni(cs, n=3):
    """punti dove il tratto è più largo (trasformata distanza), ben distanziati"""
    b = cs.bounds(); W = int((b[2] - b[0]) / PX) + 20; H = int((b[3] - b[1]) / PX) + 20
    img = np.zeros((H, W), np.uint8)
    for p in cs.to_polygons():
        q = np.array([[(x - b[0]) / PX + 10, (b[3] - y) / PX + 10] for x, y in p], np.int32)
        t = np.zeros_like(img); cv2.fillPoly(t, [q], 1); img ^= t
    dist = cv2.distanceTransform(img, cv2.DIST_L2, 5) * PX
    scelti = []
    ordine = np.dstack(np.unravel_index(np.argsort(-dist, axis=None), dist.shape))[0]
    for yy, xx in ordine[:200000]:
        if dist[yy, xx] < 1.7: break
        x = b[0] + (xx - 10) * PX; y = b[3] - (yy - 10) * PX
        if all((x - a) ** 2 + (y - c) ** 2 > 18 ** 2 for a, c, _ in scelti):
            scelti.append((x, y, dist[yy, xx]))
        if len(scelti) == n: break
    return scelti

def main():
    os.makedirs(os.path.join(QUI, "parti"), exist_ok=True)
    rapporto = {}
    for nome in FONT:
        lt = lettere(nome)
        torta = []
        for i, (ch, cs0) in enumerate(lt.items()):
            cs = cs0.mirror([1, 0])                    # faccia a vista sul piatto (z=0): disegno specchiato
            corpo = Manifold.extrude(cs, SPESS)
            pts = spuntoni(cs)
            for x, y, dd in pts:
                d = min(SP_D, 2 * (dd - 0.4))           # nei tratti sottili lo spuntone è più fine (min 2,6 mm)
                sp = Manifold.cylinder(SP_L, d / 2, SP_PUNTA / 2, 32).translate([x, y, SPESS - 0.01])
                corpo = corpo + sp
            # in piedi: faccia leggibile verso -Y, spuntoni verso +Y (dietro)
            in_piedi = corpo.rotate([-90, 0, 0]).rotate([0, 180, 0])
            zb = in_piedi.bounding_box(); in_piedi = in_piedi.translate([0, 0, -zb[2]])
            # sulla torta (Ø 20 cm, alta 10): retro appoggiato al fianco, spuntoni dentro
            th = (i - 1) * 31.0
            torta.append(in_piedi.translate([0, -TORTA_R, 28]).rotate([0, 0, th]))
            f = os.path.join(QUI, "parti", f"{nome}_{ch}.stl"); salva_stl(in_piedi, f)
            json.dump([{"stl": f, "colore": ROSSO}], open(os.path.join(QUI, "parti", f"{nome}_{ch}.json"), "w"))
            b = cs.bounds()
            rapporto[f"{nome} {ch}"] = "%.1f × %.1f mm, spuntoni Ø %s" % (b[2] - b[0], b[3] - b[1], ", ".join("%.1f" % min(SP_D, 2 * (p[2] - 0.4)) for p in pts))
        ft = os.path.join(QUI, "parti", f"{nome}_lettere_torta.stl"); salva_stl(torta[0] + torta[1] + torta[2], ft)
        fc = os.path.join(QUI, "parti", "torta.stl"); salva_stl(Manifold.cylinder(100, TORTA_R, TORTA_R, 160), fc)
        json.dump([{"stl": fc, "colore": "#F4ECE0"}, {"stl": ft, "colore": ROSSO}],
                  open(os.path.join(QUI, "parti", f"{nome}_torta.json"), "w"))
    for k, v in rapporto.items(): print(k, v)

if __name__ == "__main__":
    main()
