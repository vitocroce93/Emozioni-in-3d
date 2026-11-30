#!/usr/bin/env python3
"""
Emozioni in 3D - Calamaro (ciondolo/portachiavi) con 10 tentacoli a perline, print-in-place.
Mantello affusolato a punta con due pinne, anellino sulla punta, occhi a parte (fori ai lati in basso).
Stesso sistema del portachiavi polpo: perline con perno a rombo, colonnina centrale da staccare.
8 tentacoli corti e 2 "lunghi" con la punta a paletta.
Uso: python3 calamaro.py [posa]
"""
import os, sys, glob
import numpy as np
from manifold3d import CrossSection, Manifold
QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import portachiavi_polpo as P                     # noqa: E402
from portachiavi_polpo import rev, rombo, perla, G, STELO_D, ROMBO_D, COLLO, LINK, PERLA_H, salva  # noqa: E402
from rotondi import occhio, foro_occhio             # noqa: E402
from genera_addobbi import scrivi_3mf, COLORI       # noqa: E402

N_TENT, R_TENT, N_PERLE = 10, 12.0, 4
PERLA_D = 6.0
R_MANT = 13.0          # raggio del mantello alla base
H_MANT = 40.0          # altezza del mantello sopra la base (punta)

def perla_d(cx, cy, z0, d):
    r = d / 2
    return rev([(0, 0), (r - 1.1, 0), (r, 1.1), (r, PERLA_H - 2.0), (r - 1.3, PERLA_H), (0, PERLA_H)]).translate([cx, cy, z0])

def paletta(cx, cy, z0, ang):
    """Punta dei 2 tentacoli lunghi: perla allargata a rombo piatto (paletta)."""
    r = 3.9   # larga di lato (tangente), stretta verso il centro: non tocca la colonnina né i vicini
    m = rev([(0, 0), (r - 1.4, 0), (r, 1.4), (r, PERLA_H - 2.4), (r - 2.0, PERLA_H), (0, PERLA_H)]).scale([0.7, 1.0, 1.0])
    return m.rotate([0, 0, ang]).translate([cx, cy, z0])

def costruisci():
    pezzi, art = [], []
    z_top_tent = N_PERLE * PERLA_H + (N_PERLE - 1) * LINK
    for k in range(N_TENT):
        a = np.radians(360 / N_TENT * k + 18)
        cx, cy = R_TENT * np.cos(a), R_TENT * np.sin(a)
        lungo = k in (2, 7)
        prev = None
        for j in range(N_PERLE):
            z0 = j * (PERLA_H + LINK)
            if j == 0 and lungo: pz = paletta(cx, cy, z0, np.degrees(a))
            else: pz = perla_d(cx, cy, z0, PERLA_D + (0.6 if lungo else 0) - 0.25 * (N_PERLE - 1 - j) * 0)
            pezzi.append((f"t{k}_{j}", pz)); idx = len(pezzi) - 1
            if prev is not None: art.append((idx, prev, (cx, cy)))
            prev = idx
        art.append(("testa", prev, (cx, cy)))
    # mantello: base arrotondata con cono a 45 gradi sotto, poi affusolato fino alla punta
    r_corpo = R_TENT - PERLA_D / 2 - G - 0.6
    r_collo = 0.9
    q = R_MANT
    z_b = z_top_tent + LINK + 1.2 + (q - r_corpo)          # quota della base larga del mantello
    prof = [(0, z_b - (q - r_collo)), (r_collo, z_b - (q - r_collo)), (q, z_b)]
    for t in np.linspace(0, 1, 24)[1:]:
        r = q * (1 - t) ** 0.85 * (1 + 0.12 * np.sin(t * np.pi))
        prof.append((max(r, 1.6), z_b + H_MANT * t))
    prof.append((0, z_b + H_MANT))
    mantello = rev(prof)
    # pinne: due rombi sottili sui fianchi della parte alta (bordo inferiore a 45 gradi)
    pinne = Manifold()
    for sx in (1, -1):
        zc = z_b + H_MANT * 0.66
        rl = q * (1 - 0.66) ** 0.85
        fin = CrossSection([np.array([(0, zc - 4), (sx * (rl + 9), zc + 5), (0, zc + 15)])])
        if sx < 0: fin = CrossSection([np.array([(0, zc - 4), (0, zc + 15), (sx * (rl + 9), zc + 5)])])
        pinne = pinne + Manifold.extrude(fin, 2.4).translate([0, 0, -1.2]).rotate([90, 0, 0])
    z_punta = z_b + H_MANT
    anello = Manifold.revolve(CrossSection.circle(1.4).translate([3.3, 0]), 0, 360).rotate([90, 0, 0]).translate([0, 0, z_punta + 2.0])
    supporto = rev([(0, 0), (r_corpo, 0), (r_corpo, z_b - (q - r_collo) - 1.0 - (r_corpo - r_collo)),
                    (r_collo, z_b - (q - r_collo) - 1.0), (r_collo, z_b - (q - r_collo) + 0.01), (0, z_b - (q - r_collo) + 0.01)])
    testa = mantello + pinne + anello + supporto
    costruisci.supporto = supporto
    occhi = []
    for sx in (-1, 1):
        th = np.radians(32 * sx); el = np.radians(8)
        d = np.array([np.sin(th) * np.cos(el), -np.cos(th) * np.cos(el), np.sin(el)])
        zc = z_b + 6.0
        rr = q * (1 - 6.0 / H_MANT) ** 0.85 * (1 + 0.12 * np.sin(6.0 / H_MANT * np.pi))
        p = np.array([0, 0, zc]) + np.array([d[0], d[1], 0]) / np.linalg.norm(d[:2]) * (rr - 2.2)
        testa = testa - foro_occhio(p, d, 3.2, 8.0)
        occhi.append((p, d))
    pezzi.append(("testa", testa)); it = len(pezzi) - 1
    for sopra, sotto, (cx, cy) in art:
        if sopra == "testa": sopra = it
        zt = pezzi[sotto][1].bounding_box()[5]
        zc = zt - COLLO - G - ROMBO_D / 2
        pezzi[sotto] = (pezzi[sotto][0], pezzi[sotto][1] - rombo(ROMBO_D, cx, cy, zc, allarga=G)
                        - Manifold.cylinder(zt - zc + 0.02, STELO_D / 2 + G, STELO_D / 2 + G, 32).translate([cx, cy, zc]))
        stelo = Manifold.cylinder(zt + LINK - zc + 0.8, STELO_D / 2, STELO_D / 2, 32).translate([cx, cy, zc])
        pezzi[sopra] = (pezzi[sopra][0], pezzi[sopra][1] + rombo(ROMBO_D, cx, cy, zc) + stelo)
    return pezzi, occhi, it

def main(posa=False):
    pezzi, occhi, it = costruisci()
    ms = [m for _, m in pezzi]
    tocchi = sum((ms[i] ^ ms[j]).volume() for i in range(len(ms)) for j in range(i + 1, len(ms)))
    print("calamaro: pezzi", len(ms), "| compenetrazione (deve essere 0):", round(tocchi, 3), "mm3")
    print("perla tirata giù di 1,5 mm: contatto", round((ms[1] ^ ms[0].translate([0, 0, -1.5])).volume(), 2), "mm3 (deve essere > 0)")
    tutto = Manifold()
    for m in ms: tutto = tutto + m
    b = tutto.bounding_box(); print(f"ingombro {b[3]-b[0]:.1f} x {b[4]-b[1]:.1f} x {b[5]-b[2]:.1f} mm, volume {tutto.volume()/1000:.1f} cm3, quota min {b[2]:.2f}")
    COLORI.update({"rosa": "#E86A7A", "bianco": "#F4F4F0", "nero": "#202020"})
    ob, on = occhio(4.4, 2.2, 3.0)
    scrivi_3mf(os.path.join(QUI, "stampa", "calamaro.3mf"), [("calamaro", [("corpo", "rosa", tutto)], (0, 0))])
    scrivi_3mf(os.path.join(QUI, "stampa", "calamaro_occhi.3mf"), [(f"occhio_{i}", [("bianco", "bianco", ob), ("nero", "nero", on)], (i * 12 - 6, 0)) for i in range(2)])
    if posa:
        for f in glob.glob(os.path.join(QUI, "parti", "calposa_*.stl")): os.remove(f)
        rng = np.random.default_rng(9)
        for k in range(N_TENT):
            a = np.radians(360 / N_TENT * k + 18); cx, cy = R_TENT * np.cos(a), R_TENT * np.sin(a)
            cum = [((j + 1) * PERLA_H + j * LINK + LINK / 2, -(8 + 6 * (N_PERLE - 1 - j) + rng.uniform(-4, 4))) for j in reversed(range(N_PERLE))]
            for j in range(N_PERLE):
                m = pezzi[k * N_PERLE + j][1]
                for zp, ang in cum[:N_PERLE - j][::-1]:
                    m = m.translate([-cx, -cy, -zp]).rotate([0, 0, -np.degrees(a)]).rotate([0, ang, 0]).rotate([0, 0, np.degrees(a)]).translate([cx, cy, zp])
                salva(m, f"calposa_t{k}_{j}_rosa.stl")
        salva(pezzi[it][1] - Manifold.cylinder(costruisci.supporto.bounding_box()[5] - 0.6, 30, 30, 32), "calposa_testa_rosa.stl")
        for i, (p, d) in enumerate(occhi):
            d = np.array(d); rz = np.degrees(np.arctan2(d[1], d[0])); ry = np.degrees(np.arccos(d[2]))
            for nm, m in (("bianco", ob), ("nero", on)):
                salva(m.translate([0, 0, -3.0]).rotate([0, ry, 0]).rotate([0, 0, rz]).translate(list(np.array(p) + d * 2.0)), f"calposa_occhio{i}_{nm}.stl")

if __name__ == "__main__":
    main(posa=len(sys.argv) > 1 and sys.argv[1] == "posa")
