#!/usr/bin/env python3
"""
Emozioni in 3D - Puntale PIN-UP Cafe: medaglione da 18 cm per la punta curva dell'albero.

  medaglione_fronte / medaglione_retro : due metà con il logo tondo a colori (intarsio a
      filo, 4 colori AMS: bianco, grigio, rosso, blu) sulla faccia appoggiata al piatto.
      Si uniscono dal retro con 4 perni a pressione. In cima c'è un occhiello con una
      sede tagliata a metà: l'ultimo anello della catenella resta chiuso dentro.
  catenella : 4 anelli stampati già concatenati (inclinati a 45 gradi, senza supporti).

Uso: python3 genera_puntale.py
"""
import json, os, sys
import numpy as np, cv2
from manifold3d import CrossSection, Manifold, FillRule, JoinType, set_circular_segments

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, "..", "addobbi-natale"))
from genera_addobbi import scrivi_3mf, COLORI, cerchio, estrudi, rivoluzione, arrotonda  # noqa: E402
LOGHI = os.path.join(QUI, "..", "loghi")
set_circular_segments(180)
R = JoinType.Round
COLORI.update({"bianco": "#F4F4F0", "grigio": "#62665F", "rosso": "#962837", "blu": "#28506E"})

# ----------------------------------------------------------------- parametri
DIAMETRO = 180.0
SPESSORE_META = 6.0          # ogni metà; medaglione intero 12 mm
INTARSIO = 0.6               # 3 strati colorati sulla faccia a vista
SMUSSO = 1.0
BORDO_COLORE = "grigio"      # anello colorato vicino al bordo
PERNI_R, PERNO_D, PERNO_H, GIOCO_PERNO = 55.0, 6.0, 4.0, 0.1   # incastro a pressione
# occhiello in cima
OCCH_LARGO, OCCH_ALTO = 14.0, 13.0
FORO_OCCH = 2.3              # raggio della sede in cui passa l'anello della catena
# catenella
TUBO = 1.6                   # raggio del filo dell'anello
INT_L, INT_W = 20.0, 8.0     # luce interna dell'anello
N_ANELLI, PASSO = 4, 15.0

def carica_logo_colori(prefisso):
    info = json.load(open(os.path.join(LOGHI, prefisso + ".json")))
    px, W, H = info["mm_per_px"], info["px_w"], info["px_h"]
    out = {}
    for col in info["layers"]:
        m = (cv2.imread(os.path.join(LOGHI, f"{prefisso}_{col}.png"), 0) > 127).astype(np.uint8)
        cnts, _ = cv2.findContours(m, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
        polys = [np.column_stack([(c[:, 0, 0] + 0.5 - W / 2) * px, (H / 2 - c[:, 0, 1] - 0.5) * px])
                 for c in (cv2.approxPolyDP(c, 0.7, True) for c in cnts) if len(c) >= 3]
        out[col] = CrossSection(polys, FillRule.EvenOdd)
    return out

def sagoma():
    disco = cerchio(DIAMETRO / 2)
    r = DIAMETRO / 2
    tab = arrotonda(CrossSection.square([OCCH_LARGO, OCCH_ALTO + 6]).translate([-OCCH_LARGO / 2, r - 6]), 3.0)
    return disco + tab

def meta(con_perni):
    """Una metà, faccia a vista sul piatto (z=0), retro a z=SPESSORE_META."""
    s2d = sagoma()
    h = SPESSORE_META
    corpo = (estrudi(s2d.offset(-SMUSSO, R), h, 0) + estrudi(s2d, h - SMUSSO, SMUSSO)).hull() \
        if False else estrudi(s2d.offset(-SMUSSO, R), SMUSSO + 0.01, 0) + estrudi(s2d, h - SMUSSO, SMUSSO)
    # smusso 45 gradi sul bordo a vista: si stampa senza problemi
    sm = Manifold()
    for i in range(5):
        t = (i + 1) / 5 * SMUSSO
        sm = sm + estrudi(s2d.offset(-SMUSSO + t, R), SMUSSO / 5 + 0.01, (i) * SMUSSO / 5)
    corpo = sm + estrudi(s2d, h - SMUSSO, SMUSSO)

    # logo a colori (specchiato: la faccia a vista è sotto) + anello colorato vicino al bordo
    logo = carica_logo_colori("logo_tondo_grande")
    anello = cerchio(DIAMETRO / 2 - 3.0) - cerchio(DIAMETRO / 2 - 7.0)
    colori = {}
    for c, cs in logo.items():
        colori[c] = cs.mirror([1, 0])
    colori[BORDO_COLORE] = colori.get(BORDO_COLORE, CrossSection()) + anello
    tutti = CrossSection()
    for cs in colori.values(): tutti = tutti + cs
    corpo = corpo - estrudi(tutti, INTARSIO + 0.01, -0.01)
    parti = [("bianco", None)]
    for c, cs in colori.items():
        parti.append((c, estrudi(cs, INTARSIO, 0)))

    # sede dell'occhiello: mezzo cilindro lungo X sul piano di unione
    yo = DIAMETRO / 2 + OCCH_ALTO - 5.0
    sede = Manifold.cylinder(OCCH_LARGO + 4, FORO_OCCH, FORO_OCCH, 48).rotate([0, 90, 0]) \
        .translate([-(OCCH_LARGO + 4) / 2, yo, h])
    corpo = corpo - sede
    # perni / fori a 45 gradi, simmetrici (le due metà combaciano capovolte)
    for a in (45, 135, 225, 315):
        x, y = PERNI_R * np.cos(np.radians(a)), PERNI_R * np.sin(np.radians(a))
        if con_perni:
            p = Manifold.cylinder(PERNO_H, PERNO_D / 2, PERNO_D / 2 - 0.3, 40).translate([x, y, h - 0.01])
            corpo = corpo + p
        else:
            corpo = corpo - Manifold.cylinder(PERNO_H + 0.6, PERNO_D / 2 + GIOCO_PERNO, PERNO_D / 2 + GIOCO_PERNO, 40) \
                .translate([x, y, h - PERNO_H - 0.6])
    parti[0] = ("bianco", corpo)
    return parti, yo

def anello_catena():
    """Anello ovale (luce INT_L x INT_W) nel piano XY, centrato nell'origine."""
    a, b = INT_L / 2 + TUBO, INT_W / 2 + TUBO      # semiassi della linea media
    rr = b                                          # raggio delle curve
    pts = []
    for t in np.linspace(0, 2 * np.pi, 120, endpoint=False):
        # stadio: due semicerchi + due lati dritti
        c, s = np.cos(t), np.sin(t)
        x = (a - rr) * np.sign(c) + rr * c if abs(c) > 1e-9 else 0.0
        pts.append((x, rr * s))
    linea = np.array(pts)
    m = Manifold()
    for p, q in zip(linea, np.roll(linea, -1, 0)):
        m = m + (Manifold.sphere(TUBO, 20).translate([p[0], p[1], 0]) + Manifold.sphere(TUBO, 20).translate([q[0], q[1], 0])).hull()
    return m

def catenella():
    base = anello_catena()
    m = Manifold()
    for i in range(N_ANELLI):
        ang = 45 if i % 2 == 0 else -45
        m = m + base.rotate([ang, 0, 0]).translate([i * PASSO, 0, 0])
    b = m.bounding_box()
    return m.translate([-(b[0] + b[3]) / 2, -(b[1] + b[4]) / 2, -b[2]])

def salva_stl(m, nome):
    import trimesh
    me = m.to_mesh()
    trimesh.Trimesh(np.asarray(me.vert_properties)[:, :3], np.asarray(me.tri_verts), process=False) \
        .export(os.path.join(QUI, "parti", nome))

def main():
    fronte, yo = meta(con_perni=False)
    retro, _ = meta(con_perni=True)
    cat = catenella()
    # controlli
    anelli = cat.decompose()
    print("anelli catenella:", len(anelli))
    inter = sum((anelli[i] ^ anelli[j]).volume() for i in range(len(anelli)) for j in range(i + 1, len(anelli)))
    print("compenetrazione tra anelli (deve essere 0):", round(inter, 4), "mm3")
    for nome, parti in (("medaglione_fronte", fronte), ("medaglione_retro", retro)):
        for c, m in parti:
            assert m.status().name == "NoError"
            salva_stl(m, f"{nome}_{c}.stl")
        tot = sum(m.volume() for _, m in parti)
        b = parti[0][1].bounding_box()
        print(f"{nome}: {b[3]-b[0]:.1f} x {b[4]-b[1]:.1f} x {b[5]-b[2]:.1f} mm, volume pieno {tot/1000:.0f} cm3")
        scrivi_3mf(os.path.join(QUI, "stampa", f"{nome}.3mf"), [(nome, [(c, c, m) for c, m in parti], (0, 0))])
    salva_stl(cat, "catenella.stl")
    scrivi_3mf(os.path.join(QUI, "stampa", "catenella.3mf"), [("catenella", [("catenella", "grigio", cat)], (0, 0))])
    b = cat.bounding_box(); print(f"catenella: {b[3]-b[0]:.1f} x {b[4]-b[1]:.1f} x {b[5]-b[2]:.1f} mm")
    json.dump({"occhiello_y": yo, "spessore_meta": SPESSORE_META, "passo": PASSO, "n_anelli": N_ANELLI},
              open(os.path.join(QUI, "parti", "info.json"), "w"))

if __name__ == "__main__":
    main()
