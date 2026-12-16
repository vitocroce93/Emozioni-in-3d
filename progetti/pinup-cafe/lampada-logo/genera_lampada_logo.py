#!/usr/bin/env python3
"""
Lampada col logo tondo PIN-UP Cafe (versione completa, con «FOOD · ON · MUSIC · NOW»). Contorno nero dritto.
Grande quanto il piatto della P2S. Si accendono SOLO le parti bianche: blu, rosso e grigio
sono spessi e coprenti, quindi restano scuri e risaltano sul bianco luminoso.

Pezzi (nessun supporto):
  frontale  il logo, stampato a colori con l'AMS, faccia sul piatto. Bianco spesso 1 mm (fa passare
            la luce); blu, rosso e grigio spessi 2,4 mm (non la fanno passare).
  guscio    nero: le pareti seguono il contorno del logo; davanti un bordino di 1,5 mm dove si appoggia
            il frontale (va fermato con qualche goccia di colla). Dentro, un unico vano per i LED.
  retro     nero: si incastra nel guscio. Foro per il cavo, 2 asole, marchio Emozioni in 3D.

Uso: python3 genera_lampada_logo.py [--lungo 244]
"""
import argparse, json, os, sys
import numpy as np, cv2
from manifold3d import Manifold, CrossSection, FillRule, JoinType, OpType, set_circular_segments
QUI = os.path.dirname(os.path.abspath(__file__))
LOGHI = os.path.join(QUI, "..", "loghi")
sys.path.insert(0, os.path.join(QUI, "..", "..", "emozioni-in-3d", "primo-compleanno"))
from genera import scrivi_3mf, COLORI, salva_stl   # noqa: E402
from marchio import incidi_marchio                 # noqa: E402
set_circular_segments(64)
R = JoinType.Round
COLORI.update({"bianco": "#F4F4F0", "nero": "#1C1C1C", "grigio": "#62665F", "rosso": "#96263A", "blu": "#2A5070"})

BIANCO_T, COLORE_T = 1.0, 2.4   # spessori del frontale: bianco (luce) e colori (coprenti)
BORDO = 3.0                     # parete del guscio attorno al logo
LABBRO_F, LABBRO_F_T = 1.5, 1.2 # bordino davanti che tiene il frontale
GIOCO = 0.2
PROF = 32.0                     # profondità del guscio
RETRO, LABBRO = 2.0, 4.0

def maschera(nome):
    m = cv2.imread(os.path.join(LOGHI, f"logo_tondo_grande_{nome}.png"), 0)
    m = cv2.GaussianBlur(m, (17, 17), 0)                  # i bordi dell'immagine sono seghettati: li ammorbidisco
    return (m > 127).astype(np.uint8)

def in_cs(m, px, W, H, pieno=False):
    modo = cv2.RETR_EXTERNAL if pieno else cv2.RETR_LIST
    cnts, _ = cv2.findContours(m, modo, cv2.CHAIN_APPROX_NONE)
    polys = [np.column_stack([(c[:, 0] + 0.5 - W / 2) * px, (H / 2 - c[:, 1] - 0.5) * px])
             for c in (cv2.approxPolyDP(c, 2.0, True).reshape(-1, 2).astype(float) for c in cnts) if len(c) >= 3]
    return CrossSection(polys, FillRule.EvenOdd if not pieno else FillRule.Positive)

def cerca(zona, forma, vicino):
    """posizione più vicina a `vicino` dove `forma` (centrata in 0) sta tutta dentro `zona`"""
    b = zona.bounds()
    for x, y in sorted(((x, y) for x in np.arange(b[0], b[2], 1.0) for y in np.arange(b[1], b[3], 1.0)),
                       key=lambda p: (p[0] - vicino[0]) ** 2 + (p[1] - vicino[1]) ** 2):
        if (forma.translate([x, y]) - zona).area() < 1e-6:
            return forma.translate([x, y])
    raise SystemExit("nessun posto")

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--lungo", type=float, default=244.0)
    ap.add_argument("--solo-bianco", action="store_true", help="colori spessi: si accende solo il bianco")
    a = ap.parse_args()
    info = json.load(open(os.path.join(LOGHI, "logo_tondo_grande.json")))
    px, W, H = info["mm_per_px"], info["px_w"], info["px_h"]
    m = {c: maschera(c) for c in ("grigio", "rosso", "blu")}
    tutto = np.maximum.reduce(list(m.values()))
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (81, 81))
    chiuso = cv2.morphologyEx(tutto, cv2.MORPH_CLOSE, k)       # chiude le fessure tra anello e fasce
    sil = in_cs(chiuso, px, W, H, pieno=True)                  # contorno esterno, pieno (bianco compreso)
    col = {c: in_cs(v, px, W, H) for c, v in m.items()}
    b = sil.bounds(); s = a.lungo / max(b[2] - b[0], b[3] - b[1]); c0 = [-(b[0] + b[2]) / 2, -(b[1] + b[3]) / 2]
    arte = lambda cs: cs.translate(c0).scale([s, s])          # coordinate "arte": come si vede il logo
    sil = arte(sil).offset(0.6, R).offset(-0.6, R)
    col = {c: (arte(v) ^ sil) for c, v in col.items()}
    col["blu"] = col["blu"] - col["rosso"] - col["grigio"]; col["grigio"] = col["grigio"] - col["rosso"]
    bianco = sil - CrossSection.batch_boolean(list(col.values()), OpType.Add)
    # pulizia: via le schegge sottili (< 0,4 mm) e i vertici quasi coincidenti, che sporcano la triangolazione
    pulisci = lambda cs: CrossSection.compose([p for p in cs.offset(-0.2, R).offset(0.2, R).simplify(0.02).decompose() if p.area() > 1.0])
    bianco = pulisci(bianco); col = {c: pulisci(v) for c, v in col.items()}
    sb = sil.bounds()
    print("logo mm: %.1f × %.1f" % (sb[2] - sb[0], sb[3] - sb[1]))

    # la faccia a vista è quella sul piatto: frontale e guscio si disegnano specchiati
    sp = lambda cs: cs.mirror([0, 1])
    # --- frontale (faccia a z=0)
    fr = [("bianco", "bianco", Manifold.extrude(sp(bianco), BIANCO_T))] + \
         [(c, c, Manifold.extrude(sp(v), COLORE_T if a.solo_bianco else BIANCO_T)) for c, v in col.items()]
    fr = [p for p in fr if p[2].volume() > 0.01]
    # --- guscio
    # contorno esterno a linee dritte (inviluppo convesso del logo), non segue la fascia PIN-UP
    dritto = sil.hull()
    est = sp(dritto.offset(BORDO, R)); dentro = sp(sil.offset(GIOCO, R)); vano = sp(dritto.offset(GIOCO, R))
    T_FR = COLORE_T if a.solo_bianco else BIANCO_T
    guscio = Manifold.extrude(est, PROF) - Manifold.extrude(dentro, T_FR + 0.01).translate([0, 0, LABBRO_F_T]) \
             - Manifold.extrude(vano, PROF).translate([0, 0, LABBRO_F_T + T_FR])
    guscio = guscio - Manifold.extrude(sp(sil.offset(-LABBRO_F, R)), LABBRO_F_T + 0.2).translate([0, 0, -0.1])
    # --- retro (disegnato in coordinate "arte": girato sul guscio combacia)
    retro = Manifold.extrude(dritto.offset(BORDO, R), RETRO)
    lab = dritto
    lab = lab.offset(-GIOCO, R)
    retro = retro + Manifold.extrude(lab - lab.offset(-1.6, R), LABBRO).translate([0, 0, RETRO])
    zona = dritto.offset(-6, R)
    asola = (CrossSection.circle(4.0) + CrossSection.circle(2.0).translate([0, 7])).hull()   # parte stretta in alto
    h = sb[3] - sb[1]; w = sb[2] - sb[0]
    buchi = [cerca(zona, asola, (sb[0] + 0.3 * w, sb[1] + 0.72 * h)), cerca(zona, asola, (sb[0] + 0.7 * w, sb[1] + 0.72 * h))]
    buchi.append(cerca(zona, CrossSection.circle(3.5), (0, sb[1] + 0.12 * h)))                 # cavo, in basso
    for bu in buchi:
        retro = retro - Manifold.extrude(bu, RETRO + 1).translate([0, 0, -0.5])
    retro = incidi_marchio(retro, dritto, 0.25 * w, larg_min=0.12 * w, prof=0.8,
                           evita=CrossSection.batch_boolean(buchi, OpType.Add), vicino=(0, 0))

    # --- montaggio (per le immagini): frontale dentro il guscio, retro girato dietro
    fr_mont = [(n, c, p.translate([0, 0, LABBRO_F_T])) for n, c, p in fr]
    retro_mont = retro.rotate([180, 0, 0]).translate([0, 0, PROF + RETRO])
    tutti = [("guscio", "nero", guscio), ("retro", "nero", retro_mont)] + fr_mont
    for i in range(len(tutti)):
        for j in range(i + 1, len(tutti)):
            v = (tutti[i][2] ^ tutti[j][2]).volume()
            assert v < 0.05, (tutti[i][0], tutti[j][0], v)
    os.makedirs(os.path.join(QUI, "parti"), exist_ok=True); os.makedirs(os.path.join(QUI, "stampa"), exist_ok=True)
    in_piedi = lambda mm: mm.rotate([-90, 0, 0]).translate([0, 0, h / 2 + BORDO])
    scena = []
    for n, c, p in tutti:
        f = os.path.join(QUI, "parti", n + ".stl"); salva_stl(in_piedi(p), f); scena.append({"stl": f, "colore": COLORI[c]})
    json.dump(scena, open(os.path.join(QUI, "parti", "scena.json"), "w"))
    # --- file di stampa
    al = lambda mm: mm.translate([-est.bounds()[0] + 2, -est.bounds()[1] + 2, 0])
    scrivi_3mf(os.path.join(QUI, "stampa", "1_frontale_colori.3mf"), [("frontale", [(n, c, al(p)) for n, c, p in fr], (0, 0))])
    scrivi_3mf(os.path.join(QUI, "stampa", "2_guscio_nero.3mf"), [("guscio", [("guscio", "nero", al(guscio))], (0, 0))])
    rb = retro.bounding_box()
    scrivi_3mf(os.path.join(QUI, "stampa", "3_retro_nero.3mf"), [("retro", [("retro", "nero", retro.translate([-rb[0] + 2, -rb[1] + 2, 0]))], (0, 0))])
    eb = est.bounds()
    print("guscio ingombro mm: %.1f × %.1f × %.0f" % (eb[2] - eb[0], eb[3] - eb[1], PROF + RETRO))
    for n, c, p in fr + [("guscio", "", guscio), ("retro", "", retro)]:
        print(f"  {n}: {p.volume() / 1000:.1f} cm³")

if __name__ == "__main__":
    main()
