#!/usr/bin/env python3
"""
Emozioni in 3D - Portachiavi polpo con tentacoli a perline (print-in-place).

Si stampa IN PIEDI, già montato, senza supporti:
  - testa: cupola + cono a 45 gradi sotto + piccolo corpo centrale che arriva al piatto
    e regge tutto; anellino in cima per l'anello del portachiavi; due fori per gli occhi.
  - 8 tentacoli, ognuno con 3 perline in colonna. Ogni perlina (e la testa) ha sotto un
    PERNO A ROMBO (due coni a 45 gradi) chiuso nella camera della perlina sotto: il perno
    si muove (dondola e sale/scende) ma è più largo del foro, quindi non esce.
  - occhi stampati a parte (bianco, pupilla nera sopra: un colore per strato) con un
    perno da infilare a pressione nella testa.
Uso: python3 portachiavi_polpo.py
"""
import os, sys
import numpy as np
from manifold3d import CrossSection, Manifold, set_circular_segments

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, "..", "addobbi-natale"))
from genera_addobbi import scrivi_3mf, COLORI  # noqa: E402
set_circular_segments(64)

G = 0.4                      # gioco nelle articolazioni
N_TENT, R_TENT = 8, 10.2     # tentacoli e raggio a cui stanno
PERLA_D, PERLA_H = 6.4, 7.0  # perline
LINK = 1.6                   # spazio verticale tra due perline (si vede il perno)
N_PERLE = 3
STELO_D, ROMBO_D = 2.2, 4.0  # perno: stelo e diametro massimo del rombo
COLLO = 1.0                  # spessore del bordo che chiude la camera
R_TESTA = 13.5
FORO_OCCHIO, PERNO_OCCHIO = 3.2, 3.0

def rev(prof):
    return Manifold.revolve(CrossSection([np.array(prof, float)]), 0, 360)

def rombo(d, cx=0.0, cy=0.0, z=0.0, allarga=0.0):
    """Doppio cono a 45 gradi, diametro max d (+2*allarga), centrato in quota z."""
    r = d / 2 + allarga
    return rev([(0, -r - allarga), (r, 0), (0, r + allarga)]).translate([cx, cy, z])

def perla(cx, cy, z0):
    """Perlina a campana (base arrotondata, spalla in alto) tra z0 e z0+PERLA_H."""
    r = PERLA_D / 2
    prof = [(0, 0), (r - 1.2, 0), (r, 1.2), (r, PERLA_H - 2.0), (r - 1.4, PERLA_H), (0, PERLA_H)]
    return rev(prof).translate([cx, cy, z0])

def costruisci():
    pezzi = []          # (nome, Manifold)
    articolazioni = []  # (indice sopra, indice sotto, centro rombo)
    # --- tentacoli: perline dal piatto in su
    z_top_tent = N_PERLE * PERLA_H + (N_PERLE - 1) * LINK
    for k in range(N_TENT):
        a = np.radians(22.5 + 360 / N_TENT * k)
        cx, cy = R_TENT * np.cos(a), R_TENT * np.sin(a)
        prev = None
        for j in range(N_PERLE):
            z0 = j * (PERLA_H + LINK)
            pezzi.append((f"t{k}_{j}", perla(cx, cy, z0)))
            idx = len(pezzi) - 1
            if prev is not None:
                articolazioni.append((idx, prev, (cx, cy)))
            prev = idx
        tentacolo_alto = prev
        # la testa si aggancia alla perla più alta
        pezzi[tentacolo_alto] = pezzi[tentacolo_alto]
        articolazioni.append(("testa", tentacolo_alto, (cx, cy)))
    # --- testa: sfera fino a -45 gradi, poi cono tangente a 45 gradi fino al corpo centrale
    r_corpo = R_TENT - PERLA_D / 2 - G - 0.6
    q = R_TESTA * np.sqrt(0.5)                              # raggio e "profondità" del punto a -45 gradi
    z_eq = z_top_tent + LINK + 1.2 + (q - r_corpo) + q      # il cono passa sopra le perline più alte
    sfera = Manifold.sphere(R_TESTA, 96).translate([0, 0, z_eq]) ^ Manifold.cube([60, 60, 60]).translate([-30, -30, z_eq - q])
    # cono a 45 gradi fino a una punta sottile: sotto c'è il SUPPORTO da staccare dopo la stampa
    r_collo = 0.9
    z_punta = z_eq - q - (q - r_collo)
    cono = rev([(0, z_punta), (r_collo, z_punta), (q, z_eq - q), (0, z_eq - q)])
    z_collo0 = z_punta - 1.0
    z_rastr = z_collo0 - (r_corpo - r_collo)
    supporto = rev([(0, 0), (r_corpo, 0), (r_corpo, z_rastr), (r_collo, z_collo0), (r_collo, z_punta + 0.01), (0, z_punta + 0.01)])
    corpo = supporto
    costruisci.supporto = supporto
    anello = Manifold.revolve(CrossSection.circle(1.5).translate([3.6, 0]), 0, 360).rotate([90, 0, 0]).translate([0, 0, z_eq + R_TESTA + 2.4])
    testa = sfera + cono + corpo + anello
    # fori per gli occhi (sul davanti, -Y)
    occhi_pos = []
    for sx in (-1, 1):
        th = np.radians(27 * sx)
        el = np.radians(14)
        d = np.array([np.sin(th) * np.cos(el), -np.cos(th) * np.cos(el), np.sin(el)])
        p = np.array([0, 0, z_eq]) + d * (R_TESTA - 3.5)
        foro = Manifold.cylinder(8, FORO_OCCHIO / 2, FORO_OCCHIO / 2, 32)
        # orienta il cilindro lungo d
        rz = np.degrees(np.arctan2(d[1], d[0])); ry = np.degrees(np.arccos(d[2]))
        foro = foro.rotate([0, ry, 0]).rotate([0, 0, rz]).translate(list(p))
        testa = testa - foro
        occhi_pos.append((p, d))
    pezzi.append(("testa", testa))
    i_testa = len(pezzi) - 1
    # --- articolazioni: perno a rombo sotto il pezzo "sopra", camera nel pezzo "sotto"
    for sopra, sotto, (cx, cy) in articolazioni:
        if sopra == "testa": sopra = i_testa
        z_top_sotto = pezzi[sotto][1].bounding_box()[5]
        z_c = z_top_sotto - COLLO - G - ROMBO_D / 2          # centro del rombo (a riposo)
        camera = rombo(ROMBO_D, cx, cy, z_c, allarga=G)
        foro = Manifold.cylinder(z_top_sotto - z_c + 0.02, STELO_D / 2 + G, STELO_D / 2 + G, 32).translate([cx, cy, z_c])
        # svaso a 45 gradi sotto il bordo: la camera "sale" fino al foro senza sporgenze piatte
        pezzi[sotto] = (pezzi[sotto][0], pezzi[sotto][1] - camera - foro)
        base_sopra = pezzi[sopra][1].bounding_box()[2] if sopra != i_testa else None
        z_attacco = (z_top_sotto + LINK) if sopra != i_testa else z_top_sotto + LINK
        stelo = Manifold.cylinder(z_attacco - z_c + 0.8, STELO_D / 2, STELO_D / 2, 32).translate([cx, cy, z_c])
        pezzi[sopra] = (pezzi[sopra][0], pezzi[sopra][1] + rombo(ROMBO_D, cx, cy, z_c) + stelo)
    return pezzi, occhi_pos, i_testa

def occhio():
    """Occhio da stampare a parte: cupola bianca, pupilla nera in rilievo, perno sotto."""
    bianco = rev([(0, 0), (5.4, 0), (5.4, 1.2), (4.2, 3.0), (0, 3.4)])
    perno = Manifold.cylinder(3.0, PERNO_OCCHIO / 2, PERNO_OCCHIO / 2 - 0.15, 32).translate([0, 0, -3.0 + 0.01])
    nero = (Manifold.cylinder(0.8, 2.3, 2.3, 48).translate([0, 0, 3.0]) ^ rev([(0, 2.9), (5, 2.9), (5, 4.2), (0, 4.2)]))
    # il nero sta sopra il bianco (un colore per strato): taglio il bianco sopra quota 3.0
    bianco = (bianco + perno) ^ Manifold.cube([20, 20, 6.01]).translate([-10, -10, -3.0])
    nero = Manifold.cylinder(0.8, 2.6, 2.6, 48).translate([0, 0, 3.0])
    tutto_b = bianco.translate([0, 0, 3.0]); tutto_n = nero.translate([0, 0, 3.0])
    return tutto_b, tutto_n

def salva(m, nome):
    import trimesh
    me = m.to_mesh()
    trimesh.Trimesh(np.asarray(me.vert_properties)[:, :3], np.asarray(me.tri_verts), process=False).export(os.path.join(QUI, "parti", nome))

def main():
    pezzi, occhi_pos, i_t = costruisci()
    ms = [m for _, m in pezzi]
    tocchi = sum((ms[i] ^ ms[j]).volume() for i in range(len(ms)) for j in range(i + 1, len(ms)))
    print("pezzi:", len(ms), "| compenetrazione (deve essere 0):", round(tocchi, 3), "mm3")
    # ritenuta: tiro giù una perla (rispetto a quella sopra) di 1,5 mm -> il rombo tocca il bordo
    sotto = ms[0]; sopra = ms[1]
    print("perla tirata giù di 1,5 mm: contatto", round((sopra ^ sotto.translate([0, 0, -1.5])).volume(), 2), "mm3 (deve essere > 0)")
    print("perla spinta su di 1,0 mm: contatto", round((sopra ^ sotto.translate([0, 0, 1.0])).volume(), 2), "mm3 (gioco per dondolare)")
    tutto = Manifold()
    for m in ms: tutto = tutto + m
    b = tutto.bounding_box()
    print(f"polpo: {b[3]-b[0]:.1f} x {b[4]-b[1]:.1f} x {b[5]-b[2]:.1f} mm, volume {tutto.volume()/1000:.1f} cm3, quota minima {b[2]:.2f}")
    ob, on = occhio()
    import glob
    for f in glob.glob(os.path.join(QUI, "parti", "pk_*.stl")): os.remove(f)
    for i, m in enumerate(ms): salva(m, f"pk_{i:02d}.stl")
    salva(ob, "pk_occhio_bianco.stl"); salva(on, "pk_occhio_nero.stl")
    COLORI.update({"arancio": "#E8742A", "bianco": "#F4F4F0", "nero": "#202020"})
    scrivi_3mf(os.path.join(QUI, "stampa", "portachiavi_polpo.3mf"), [("portachiavi_polpo", [("polpo", "arancio", tutto)], (0, 0))])
    occhi = [("occhio_1", [("bianco", "bianco", ob), ("nero", "nero", on)], (-8, 0)),
             ("occhio_2", [("bianco", "bianco", ob), ("nero", "nero", on)], (8, 0))]
    scrivi_3mf(os.path.join(QUI, "stampa", "portachiavi_polpo_occhi.3mf"), occhi)
    import json
    json.dump({"occhi": [[list(p), list(d)] for p, d in occhi_pos]}, open(os.path.join(QUI, "parti", "pk_info.json"), "w"))

if __name__ == "__main__" and len(sys.argv) == 1:
    main()

def esporta_posa():
    """Tentacoli che penzolano un po' verso l'esterno, occhi montati (solo per i rendering)."""
    pezzi, occhi_pos, it = costruisci()
    import glob
    for f in glob.glob(os.path.join(QUI, "parti", "pkposa_*.stl")): os.remove(f)
    rng = np.random.default_rng(3)
    for k in range(N_TENT):
        a = np.radians(22.5 + 360 / N_TENT * k)
        cx, cy = R_TENT * np.cos(a), R_TENT * np.sin(a)
        ax_deg = np.degrees(a)
        trasf = []
        # dal pezzo più alto in giù: ogni perla ruota attorno al perno sopra di lei
        perle = [pezzi[k * N_PERLE + j][1] for j in range(N_PERLE)]
        cum = []
        for j in reversed(range(N_PERLE)):
            z_p = (j + 1) * PERLA_H + j * LINK + LINK / 2
            ang = -(10 + 8 * (N_PERLE - 1 - j) + rng.uniform(-4, 4))   # verso l'esterno
            cum.append((z_p, ang))
        for j in range(N_PERLE):
            m = perle[j]
            for z_p, ang in reversed(cum[:N_PERLE - j]):
                pass
            # applica le rotazioni dei perni dal più alto a quello della perla stessa
            for (z_p, ang) in cum[:N_PERLE - j][::-1]:
                m = m.translate([-cx, -cy, -z_p]).rotate([0, 0, -ax_deg]).rotate([0, ang, 0]).rotate([0, 0, ax_deg]).translate([cx, cy, z_p])
            salva(m, f"pkposa_t{k}_{j}_arancio.stl")
    testa_senza = pezzi[it][1] - Manifold.cylinder(costruisci.supporto.bounding_box()[5] - 0.6, 20, 20, 32)   # supporto già staccato
    salva(testa_senza, "pkposa_testa_arancio.stl")
    ob, on = occhio()
    for i, (p, d) in enumerate(occhi_pos):
        d = np.array(d); rz = np.degrees(np.arctan2(d[1], d[0])); ry = np.degrees(np.arccos(d[2]))
        for nome, m in (("bianco", ob), ("nero", on)):
            mm = m.translate([0, 0, -3.0]).rotate([0, ry, 0]).rotate([0, 0, rz]).translate(list(np.array(p) + d * 3.0))
            salva(mm, f"pkposa_occhio{i}_{nome}.stl")

if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "posa":
    esporta_posa()
