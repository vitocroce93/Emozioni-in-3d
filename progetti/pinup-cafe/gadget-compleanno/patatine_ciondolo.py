#!/usr/bin/env python3
"""
Emozioni in 3D - Ciondolo / portachiavi PATATINE (linea PIN-UP), ~45 mm.
Cartoccio rosso con lo stemma tondo PIN-UP inciso sul davanti, fascia bianca, patatine gialle,
anellino in cima tra le patatine. Un colore per strato: rosso -> bianco -> giallo.
Uso: python3 patatine_ciondolo.py
"""
import os, sys, json
import numpy as np, cv2
from manifold3d import CrossSection, Manifold, FillRule, JoinType
QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, "..", "addobbi-natale"))
from genera_addobbi import (scrivi_3mf, COLORI, cerchio, estrudi, arrotonda, controlla_appoggio, cambi_colore)  # noqa: E402
R = JoinType.Round
LOGHI = os.path.join(QUI, "..", "loghi")

def logo_tondo(diametro):
    """Stemma tondo PIN-UP (versione semplificata per piccole misure), tutti i colori uniti."""
    info = json.load(open(os.path.join(LOGHI, "logo_tondo.json")))
    px, W, H = info["mm_per_px"], info["px_w"], info["px_h"]
    m = np.zeros((H, W), np.uint8)
    for c in info["layers"]:
        m |= (cv2.imread(os.path.join(LOGHI, f"logo_tondo_{c}.png"), 0) > 127).astype(np.uint8)
    cnts, _ = cv2.findContours(m, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
    polys = [np.column_stack([(c[:, 0, 0] + .5 - W / 2) * px, (H / 2 - c[:, 0, 1] - .5) * px])
             for c in (cv2.approxPolyDP(c, 0.6, True) for c in cnts) if len(c) >= 3]
    s = diametro / info["width_mm"]
    return CrossSection(polys, FillRule.EvenOdd).scale([s, s])

def ciondolo():
    H, Z_BIANCO = 27.0, 22.0                     # cartoccio rosso fino a 22 mm, fascia bianca fino a 27
    rett = lambda w, d, z: estrudi(arrotonda(CrossSection.square([w, d], center=True), 2.2), 0.01, z)
    cart = (rett(20, 11, 0) + rett(27, 14.5, H - 0.01)).hull()
    dentro = (rett(18.8, 9.8, 0) + rett(25.8, 13.3, H - 0.01)).hull()
    guscio = cart - dentro                       # pelle di 0,6 mm per l'incisione
    logo = logo_tondo(17.5)
    prisma = Manifold.extrude(logo.translate([0, 11.5]), 30).rotate([90, 0, 0])     # verso -Y (davanti)
    cart = cart - (guscio ^ prisma)
    vano = (rett(27 - 2.4, 14.5 - 2.4, H - 4) + rett(27 - 2.4, 14.5 - 2.4, H + 1)).hull()
    cart = cart - vano
    rng = np.random.default_rng(5)
    pos = [(-9, -3), (-9, 3), (-5, -0.5), (-5, 4.5), (-1.6, -3.5), (1.6, 0.5), (5, -3.5), (5, 3.5), (9, -1), (9, 4), (-1.6, 4.5)]
    fritte = Manifold()
    for (x, y) in pos:
        L = rng.uniform(9, 15) - abs(x) * 0.25 + 4
        st = Manifold.cube([3, 3, L], center=True).translate([0, 0, L / 2])
        st = st.rotate([rng.uniform(-6, 6), rng.uniform(-6, 6) + x * 0.6, rng.uniform(-20, 20)]).translate([x, y, H - 4])
        fritte = fritte + st
    alto = Manifold.cube([5.2, 3.2, 17], center=True).translate([0, 0.6, H - 4 + 8.5])     # patatina centrale che regge l'anello
    anello = Manifold.revolve(CrossSection.circle(1.3).translate([3.0, 0]), 0, 360).rotate([90, 0, 0]).translate([0, 0.6, H - 4 + 17 + 2.6])
    tutto = cart + fritte + alto + anello
    big = 200
    fascia = lambda a, b: Manifold.cube([big, big, b - a]).translate([-big / 2, -big / 2, a])
    return [("rosso", tutto ^ fascia(-1, Z_BIANCO)), ("bianco", tutto ^ fascia(Z_BIANCO, H)), ("patatina", tutto ^ fascia(H, 100))]

def main():
    parti = ciondolo()
    print("appoggio:", controlla_appoggio("patatine_ciondolo", parti, sporgenza=1.0) or "ok", "| fasce:", cambi_colore(parti))
    tutto = Manifold()
    for _, m in parti: tutto = tutto + m
    b = tutto.bounding_box(); print(f"ingombro {b[3]-b[0]:.1f} x {b[4]-b[1]:.1f} x {b[5]-b[2]:.1f} mm, volume {tutto.volume()/1000:.1f} cm3")
    import trimesh
    for i, (c, m) in enumerate(parti):
        me = m.to_mesh(); trimesh.Trimesh(np.asarray(me.vert_properties)[:, :3], np.asarray(me.tri_verts)).export(os.path.join(QUI, "parti", f"pc_{i}_{c}.stl"))
    scrivi_3mf(os.path.join(QUI, "stampa", "patatine_ciondolo.3mf"), [("patatine_ciondolo", [(c, c, m) for c, m in parti], (0, 0))])

if __name__ == "__main__":
    main()
