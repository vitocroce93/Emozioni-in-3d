#!/usr/bin/env python3
"""Lettere singole «O», «n», «e» da applicare sul fianco della torta (lettering 3 Great Vibes e 5 Cookie).
Ogni lettera: piatta, spessa --spess, con 2-3 spuntoni dietro da infilare nella torta.
Si stampa con la faccia sul piatto e gli spuntoni in verticale (nessun supporto).
STL per le immagini in parti/; con --stampa anche il 3MF da stampare in stampa/.

    python3 genera_lettere.py                       # proposte: 7,5 cm, torta Ø 20 x 10 cm, Great Vibes e Cookie
    python3 genera_lettere.py --font great_vibes --largo 90 --alto 120 --spess 5 --grasso 0.8 \\
        --spuntone 30 --torta-d 250 --torta-h 150 --nome grande --stampa      # torta Ø 25 x 15 cm
"""
import argparse, os, sys, json, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from manifold3d import Manifold, CrossSection, FillRule, JoinType, set_circular_segments
QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, "..", "primo-compleanno"))
sys.path.insert(0, os.path.join(QUI, "..", "..", "pinup-cafe", "addobbi-natale"))
from genera import salva_stl   # noqa: E402
from genera_addobbi import scrivi_3mf, COLORI   # noqa: E402
set_circular_segments(48)
F = os.path.join(QUI, "font")
FONT = {"great_vibes": f"{F}/great-vibes-latin-400-normal.woff", "cookie": f"{F}/cookie-latin-400-normal.woff"}
LETTERE = ["O", "n", "e"]
ROSSO = "#B8202A"
PX = 0.05              # mm per pixel della rasterizzazione

def glifo(font, ch):
    size = 1200
    f = ImageFont.truetype(font, size); im = Image.new("L", (size * 2, size * 2)); d = ImageDraw.Draw(im)
    d.text((size // 2, size // 2), ch, font=f, fill=255)
    m = np.array(im); cnts, _ = cv2.findContours((m > 127).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    polys = [np.column_stack([c[:, 0, 0], -c[:, 0, 1]]).astype(float) for c in cnts if len(c) >= 3]
    return CrossSection(polys, FillRule.EvenOdd).simplify(0.5)

def lettere(font, alto, largo, grasso, alt_min=0.0, alt_mai=0.0):
    """ogni lettera sta dentro alto x largo mm, senza deformarla; il tratto ingrassato di `grasso` per lato.
    Con alt_min > 0: le minuscole (n, e) sono tutte alte alt_min mm, come in una scritta vera, e la
    maiuscola alta alt_mai mm."""
    out = {}
    for ch in LETTERE:
        cs = glifo(font, ch)
        b = cs.bounds(); k = min((alto - 2 * grasso) / (b[3] - b[1]), (largo - 2 * grasso) / (b[2] - b[0]))
        if alt_min > 0:
            k = ((alt_mai if ch.isupper() else alt_min) - 2 * grasso) / (b[3] - b[1])
        cs = cs.scale([k, k]); b = cs.bounds()
        out[ch] = cs.translate([-(b[0] + b[2]) / 2, -b[1]]).offset(grasso, JoinType.Round)
    return out

def spuntoni(cs, n, d_min_tratto, distanza):
    """punti dove il tratto è più largo (trasformata distanza), ben distanziati"""
    b = cs.bounds(); W = int((b[2] - b[0]) / PX) + 20; H = int((b[3] - b[1]) / PX) + 20
    img = np.zeros((H, W), np.uint8)
    for p in cs.to_polygons():
        q = np.array([[(x - b[0]) / PX + 10, (b[3] - y) / PX + 10] for x, y in p], np.int32)
        t = np.zeros_like(img); cv2.fillPoly(t, [q], 1); img ^= t
    dist = cv2.distanceTransform(img, cv2.DIST_L2, 5) * PX
    scelti = []
    ordine = np.dstack(np.unravel_index(np.argsort(-dist, axis=None), dist.shape))[0]
    for yy, xx in ordine[:400000]:
        if dist[yy, xx] < d_min_tratto: break
        x = b[0] + (xx - 10) * PX; y = b[3] - (yy - 10) * PX
        if all((x - a) ** 2 + (y - c) ** 2 > distanza ** 2 for a, c, _ in scelti):
            scelti.append((x, y, dist[yy, xx]))
        if len(scelti) == n: break
    return scelti

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--font", default="great_vibes,cookie")
    ap.add_argument("--alto", type=float, default=75.0); ap.add_argument("--largo", type=float, default=50.0)
    ap.add_argument("--spess", type=float, default=4.0, help="spessore della lettera")
    ap.add_argument("--grasso", type=float, default=0.5, help="ingrasso del tratto per lato (i tratti sottili del corsivo)")
    ap.add_argument("--spuntone", type=float, default=20.0, help="lunghezza degli spuntoni")
    ap.add_argument("--torta-d", type=float, default=200.0); ap.add_argument("--torta-h", type=float, default=100.0)
    ap.add_argument("--minuscole", type=float, default=0.0, help="altezza comune di n ed e (mm); 0 = ogni lettera larga --largo")
    ap.add_argument("--maiuscola", type=float, default=0.0, help="altezza della O (mm), con --minuscole")
    ap.add_argument("--nome", default="", help="suffisso dei file, es. grande")
    ap.add_argument("--stampa", action="store_true", help="scrive anche il 3MF in stampa/")
    a = ap.parse_args()
    k_sp = a.largo / 50.0                                # spuntoni in proporzione alla lettera
    SP_D, SP_PUNTA = min(5.0, 4.0 * k_sp), 1.4 * min(1.2, k_sp)
    R = a.torta_d / 2; suf = f"_{a.nome}" if a.nome else ""
    os.makedirs(os.path.join(QUI, "parti"), exist_ok=True)
    for nome in a.font.split(","):
        lt = lettere(FONT[nome], a.alto, a.largo, a.grasso, a.minuscole, a.maiuscola or a.minuscole * 1.2)
        torta, piatti, larghezze = [], [], []
        for ch, cs0 in lt.items():
            cs = cs0.mirror([1, 0])                    # faccia a vista sul piatto (z=0): disegno specchiato
            corpo = Manifold.extrude(cs, a.spess)
            pts = spuntoni(cs, 3, 1.3 + 0.2 * k_sp, 18.0 * k_sp)
            dd_list = []
            for x, y, dd in pts:
                d = min(SP_D, 2 * (dd - 0.4))           # nei tratti sottili lo spuntone è più fine
                dd_list.append(d)
                corpo = corpo + Manifold.cylinder(a.spuntone, d / 2, SP_PUNTA / 2, 32).translate([x, y, a.spess - 0.01])
            piatti.append((ch, corpo, dd_list))
            # in piedi: faccia leggibile verso -Y, spuntoni verso +Y (dietro)
            in_piedi = corpo.rotate([-90, 0, 0]).rotate([0, 180, 0])
            zb = in_piedi.bounding_box(); in_piedi = in_piedi.translate([0, 0, -zb[2]])
            larghezze.append(cs.bounds()[2] - cs.bounds()[0])
            torta.append(in_piedi)
            f = os.path.join(QUI, "parti", f"{nome}{suf}_{ch}.stl"); salva_stl(in_piedi, f)
            json.dump([{"stl": f, "colore": ROSSO}], open(os.path.join(QUI, "parti", f"{nome}{suf}_{ch}.json"), "w"))
            b = cs.bounds()
            print(f"{nome} {ch}: {b[2] - b[0]:.1f} x {b[3] - b[1]:.1f} mm, spessa {a.spess}, spuntoni Ø",
                  ", ".join(f"{d:.1f}" for d in dd_list), f"lunghi {a.spuntone:.0f} | {corpo.volume() / 1000 * 1.24:.1f} g")
        # sulla torta: retro appoggiato al fianco, lettere distribuite sull'arco, a metà altezza del fianco
        gap = 0.04 * a.largo
        tot = sum(larghezze) + gap * (len(larghezze) - 1)
        alt_max = max(t.bounding_box()[5] for t in torta)
        alt_O = torta[0].bounding_box()[5]
        z0 = min((a.torta_h - alt_O) / 2, a.torta_h - 8 - alt_max)   # la O centrata sul fianco, la e non esce dal bordo
        s = -tot / 2; posate = []
        for t, w in zip(torta, larghezze):
            th = np.degrees((s + w / 2) / R); s += w + gap
            posate.append(t.translate([0, -R, z0]).rotate([0, 0, th]))
        ft = os.path.join(QUI, "parti", f"{nome}{suf}_lettere_torta.stl"); salva_stl(Manifold.batch_boolean(posate, __import__("manifold3d").OpType.Add), ft)
        fc = os.path.join(QUI, "parti", f"torta{suf}.stl"); salva_stl(Manifold.cylinder(a.torta_h, R, R, 200), fc)
        json.dump([{"stl": fc, "colore": "#F4ECE0"}, {"stl": ft, "colore": ROSSO}],
                  open(os.path.join(QUI, "parti", f"{nome}{suf}_torta.json"), "w"))
        print(f"sulla torta Ø {a.torta_d:.0f}: scritta lunga {tot:.0f} mm sull'arco, da {z0:.0f} a {z0 + alt_max:.0f} mm d'altezza")
        if a.stampa:
            stampa_3mf(nome + suf, piatti)

def stampa_3mf(nome, piatti):
    """le tre lettere sul piatto della P2S (256 x 256): faccia giù, spuntoni in su"""
    os.makedirs(os.path.join(QUI, "stampa"), exist_ok=True)
    COLORI.update({"rosso": ROSSO})
    pezzi = [(ch, c.translate([-(c.bounding_box()[0] + c.bounding_box()[3]) / 2, -(c.bounding_box()[1] + c.bounding_box()[4]) / 2, 0]))
             for ch, c, _ in piatti]
    dim = {ch: (c.bounding_box()[3] - c.bounding_box()[0], c.bounding_box()[4] - c.bounding_box()[1]) for ch, c in pezzi}
    G = 10.0
    # prima fila O e n affiancate, sotto la e
    wO, hO = dim["O"]; wn, hn = dim["n"]; we, he = dim["e"]
    h1 = max(hO, hn); tot_h = h1 + G + he
    y1 = tot_h / 2 - h1 / 2; y2 = -tot_h / 2 + he / 2
    xO = -(wO + G + wn) / 2 + wO / 2; xn = xO + wO / 2 + G + wn / 2
    pos = {"O": (xO, y1), "n": (xn, y1), "e": (0.0, y2)}
    ogg = [(f"{nome}_{ch}", [("lettera", "rosso", c)], (128 + pos[ch][0], 128 + pos[ch][1])) for ch, c in pezzi]
    lim = max(wO + G + wn, we), tot_h
    print(f"3MF: ingombro sul piatto {lim[0]:.0f} x {lim[1]:.0f} mm (max 256 x 256)")
    assert lim[0] < 250 and lim[1] < 250, "non entra nel piatto"
    scrivi_3mf(os.path.join(QUI, "stampa", f"lettere_one_{nome}.3mf"), ogg)

if __name__ == "__main__":
    main()
