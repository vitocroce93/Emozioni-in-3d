#!/usr/bin/env python3
"""
Emozioni in 3D - Bomboniere Comunione e Cresima, personalizzate con nome, data ed evento.

Modelli (circa 6 cm, piatti, con foro per il nastrino):
  religiosi: colomba, calice, croce        neutri: albero (della vita), cuore, fiore
Strati: base bianca 0-3,2 mm, rilievo colorato 3,2-4,4 mm (decorazioni + testi): un colore per strato.

Uso:
  python3 genera.py --modello colomba --nome Sofia --data 12.05.2027 --evento "Prima Comunione"
  python3 genera.py --tutti            # esempi di tutti i modelli + dati per il sito (sito/modelli.json)
"""
import argparse, json, os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from manifold3d import CrossSection, Manifold, FillRule, JoinType, set_circular_segments

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, "..", "..", "pinup-cafe", "addobbi-natale"))
from genera_addobbi import scrivi_3mf, COLORI, cerchio, ellisse, poligono, arrotonda, arco, tratto, estrudi  # noqa: E402
set_circular_segments(96)
R = JoinType.Round

H_BASE, H_RIL = 3.2, 1.2
FONT_NOME = "/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf"   # = Times New Roman grassetto corsivo
FONT_TESTO = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"         # = Arial grassetto
PX = 24.0   # pixel per mm per il testo

def testo_2d(stringa, font, cx, cy, w, h):
    """Testo centrato nel riquadro (w x h mm), ridotto se non ci sta. Ritorna CrossSection in mm."""
    if not stringa: return CrossSection()
    f = ImageFont.truetype(font, int(h * PX * 1.35))
    x0, y0, x1, y1 = f.getbbox(stringa)
    img = Image.new("L", (x1 - x0 + 20, y1 - y0 + 20), 0)
    ImageDraw.Draw(img).text((10 - x0, 10 - y0), stringa, font=f, fill=255)
    m = (np.array(img) > 127).astype(np.uint8)
    cnts, _ = cv2.findContours(m, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
    hh, ww = m.shape
    polys = [np.column_stack([(c[:, 0, 0] - ww / 2), (hh / 2 - c[:, 0, 1])]) for c in (cv2.approxPolyDP(c, 0.8, True) for c in cnts) if len(c) >= 3]
    cs = CrossSection(polys, FillRule.EvenOdd)
    b = cs.bounds(); bw, bh = b[2] - b[0], b[3] - b[1]
    s = min(w / bw, h / bh)
    cs = cs.translate([-(b[0] + b[2]) / 2, -(b[1] + b[3]) / 2]).scale([s, s]).translate([cx, cy])
    return cs

def contorno(cs, d=1.4, spess=0.9):
    """Linea decorativa che segue il bordo, rientrata di d."""
    return cs.offset(-d, R) - cs.offset(-d - spess, R)

def foro_nastro(cs_sagoma, x, y):
    tab = cerchio(4.6, (x, y))
    return cs_sagoma + tab, cerchio(1.8, (x, y))

def targa(y, w=54, h=27):
    return arrotonda(CrossSection.square([w, h], center=True).translate([0, y]), 5)

def riquadri_targa(y, w=54, h=27, evento=True):
    """Riquadri per evento / nome / data dentro una targa centrata a quota y."""
    b = []
    if evento:
        b.append(("evento", 0, y + h / 2 - 5.2, w - 14, 3.6))
        b.append(("nome", 0, y + 0.3, w - 10, 8.6))
    else:
        b.append(("nome", 0, y + 3.0, w - 10, 9.5))
    b.append(("data", 0, y - h / 2 + 4.6, w - 22, 3.8))
    return b

# ----------------------------------------------------------------- modelli: (base2d, decor2d, riquadri, foro)
def colomba():
    # colomba in volo vista di lato: corpo a goccia, testa, becco, ala alzata, coda a ventaglio
    corpo = ellisse(15, 8.5, (2, 18))
    testa = cerchio(6.0, (-13, 22.5))
    collo = poligono([(-14, 17), (-8, 27), (2, 26), (2, 11)])
    becco = arrotonda(poligono([(-18.5, 24.2), (-24.5, 22.4), (-18.5, 20.6)]), 0.4)
    ala = arrotonda(poligono([(-6, 22), (-2, 36), (6, 45), (17, 47), (14, 39), (21, 40), (17, 31), (22, 30), (12, 21)]), 1.6)
    coda = arrotonda(poligono([(14, 20), (30, 27), (33, 21), (31, 14), (14, 13)]), 1.4)
    uccello = arrotonda(corpo + testa + collo + becco + ala + coda, 1.0)
    ramo = tratto([(-23, 20.5), (-27, 14), (-28.5, 8)], [0.55, 0.5, 0.45])
    for p, ang in (((-25.5, 17), 40), ((-28.6, 12.5), -35), ((-27.0, 15.2), -45), ((-29.2, 9.5), 30), ((-26.4, 11.2), 50)):
        ramo = ramo + ellisse(2.3, 1.05).rotate(ang).translate(list(p))
    t = targa(-9)
    base = arrotonda(uccello + ramo.offset(1.3, R) + t + CrossSection.square([18, 9], center=True).translate([0, 5.5]), 0.6)
    base, foro = foro_nastro(base, 10, 49.5)
    decor = contorno(t, 1.6, 0.9) + contorno(uccello, 1.3, 0.75) + ramo
    # piume dell'ala: tre archi che seguono il bordo
    for d in (4.0, 7.0):
        decor = decor + (contorno(ala, d, 0.6) ^ CrossSection.square([40, 30]).translate([-4, 30]))
    decor = decor + cerchio(1.05, (-14.5, 23.6))
    return base - foro, decor, riquadri_targa(-9), foro

def calice():
    ostia = cerchio(10.5, (0, 35))
    raggi = CrossSection()
    for a in np.linspace(0, 360, 16, endpoint=False):
        t = np.radians(a); raggi = raggi + tratto([(12.5 * np.cos(t), 35 + 12.5 * np.sin(t)), (16.5 * np.cos(t), 35 + 16.5 * np.sin(t))], [0.55, 0.3])
    coppa = (cerchio(14, (0, 20)) ^ CrossSection.square([40, 14]).translate([-20, 6])) + CrossSection.square([30, 2.4]).translate([-15, 18.6])
    stelo = CrossSection.square([4, 10]).translate([-2, -2]) + ellisse(4.2, 2.2, (0, 4))
    piede = arrotonda(poligono([(-11, -4), (11, -4), (3, 0), (-3, 0)]), 0.8)
    t = targa(-19)
    base = arrotonda(ostia.offset(6.5, R) + coppa + stelo + piede + t + CrossSection.square([18, 8], center=True).translate([0, -5]), 1.0)
    base, foro = foro_nastro(base, 0, 53)
    decor = contorno(t, 1.6, 0.9) + raggi
    decor = decor + (CrossSection.square([1.4, 11], center=True) + CrossSection.square([7.5, 1.4], center=True).translate([0, 2])).translate([0, 35])
    decor = decor + contorno(ostia, 0.8, 0.7) + (CrossSection.square([30, 1.2]).translate([-15, 15.2]) ^ coppa) + ellisse(4.2, 2.2, (0, 4)).offset(-0.0, R) - ellisse(3.2, 1.3, (0, 4))
    return base - foro, decor, riquadri_targa(-19), foro

def croce():
    v = arrotonda(CrossSection.square([13, 46], center=True).translate([0, 24]), 3)
    o = arrotonda(CrossSection.square([36, 13], center=True).translate([0, 33]), 3)
    aureola = cerchio(13, (0, 33)) - cerchio(11.2, (0, 33))
    cro = v + o
    t = targa(-12)
    base = arrotonda(cro + aureola + t, 0.8)
    base, foro = foro_nastro(base, 0, 50)
    decor = contorno(t, 1.6, 0.9) + contorno(cro, 1.4, 0.8) + (aureola.offset(-0.0, R) - cro.offset(0.6, R))
    return base - foro, decor, riquadri_targa(-12), foro

def albero():
    disco = cerchio(30, (0, 10))
    base, foro = foro_nastro(disco, 0, 41.5)
    decor = contorno(disco, 1.4, 1.0)
    y0, y1 = 4.0, 18.0                                     # tronco
    tronco = tratto([(0, y0), (0, y1)], [2.0, 1.3])
    rami = CrossSection()
    for a, l in ((30, 11.5), (150, 11.5), (65, 13), (115, 13), (90, 14)):
        t = np.radians(a); rami = rami + tratto([(0, y1 - 1), (np.cos(t) * l, y1 - 1 + np.sin(t) * l)], [0.9, 0.45])
    rng = np.random.default_rng(4)
    foglie = CrossSection()
    for _ in range(48):
        r = rng.uniform(5, 15.5); a = rng.uniform(np.radians(10), np.radians(170))
        foglie = foglie + ellisse(1.9, 1.1).rotate(rng.uniform(0, 180)).translate([np.cos(a) * r * 1.05, y1 + np.sin(a) * r * 0.95])
    radici = tratto([(0, y0), (-5.5, y0 - 2.4)], [0.8, 0.45]) + tratto([(0, y0), (5.5, y0 - 2.4)], [0.8, 0.45]) + tratto([(0, y0), (0, y0 - 2.8)], [0.8, 0.45])
    decor = decor + tronco + rami + foglie + radici
    boxes = [("evento", 0, -1.6, 26, 3.0), ("nome", 0, -7.4, 33, 6.4), ("data", 0, -12.8, 20, 3.0)]
    return base - foro, decor, boxes, foro

def cuore():
    r = 15.5
    c = (cerchio(r, (-r * 0.72, 8)) + cerchio(r, (r * 0.72, 8)) + poligono([(-26.5, 1), (26.5, 1), (0, -27)])).hull() if False else None
    lob = cerchio(r, (-11.5, 9)) + cerchio(r, (11.5, 9))
    punta = poligono([(-26.2, 4), (26.2, 4), (0, -27)])
    sag = arrotonda(lob + punta, 3.0)
    base, foro = foro_nastro(sag, 0, 24.5)
    decor = contorno(sag, 1.5, 1.0) + contorno(sag, 3.3, 0.5)
    boxes = [("evento", 0, 12.5, 26, 3.4), ("nome", 0, 4.0, 34, 8.0), ("data", 0, -4.8, 22, 3.4)]
    return base - foro, decor, boxes, foro

def fiore():
    petali = CrossSection()
    for a in np.arange(0, 360, 30):
        petali = petali + ellisse(8.2, 4.6).translate([20, 0]).rotate(a)
    centro = cerchio(17)
    sag = arrotonda(petali + centro, 0.8)
    base, foro = foro_nastro(sag, 0, 29.2)
    decor = contorno(centro.offset(0.0, R), 0.0, 0.9) if False else (centro.offset(-0.6, R) - centro.offset(-1.5, R))
    for a in np.arange(0, 360, 30):
        t = np.radians(a); decor = decor + tratto([(19.0 * np.cos(t), 19.0 * np.sin(t)), (25.5 * np.cos(t), 25.5 * np.sin(t))], [0.5, 0.4])
    boxes = [("evento", 0, 8.6, 22, 3.0), ("nome", 0, 1.2, 28, 7.0), ("data", 0, -6.8, 19, 3.0)]
    return base - foro, decor, boxes, foro

MODELLI = {
    "colomba": dict(fn=colomba, nome="Colomba", tipo="religioso", eventi=["comunione", "cresima"],
                    desc="Colomba con ramoscello d'ulivo, simbolo di pace, e targa con nome e data."),
    "calice": dict(fn=calice, nome="Calice con ostia", tipo="religioso", eventi=["comunione"],
                   desc="Il calice e l'ostia raggiante della Prima Comunione, con targa personalizzata."),
    "croce": dict(fn=croce, nome="Croce con aureola", tipo="religioso", eventi=["comunione", "cresima"],
                  desc="Croce dai bordi morbidi con aureola, sobria ed elegante."),
    "albero": dict(fn=albero, nome="Albero della vita", tipo="neutro", eventi=["comunione", "cresima"],
                   desc="Medaglione con l'albero della vita: crescita, radici e futuro."),
    "cuore": dict(fn=cuore, nome="Cuore", tipo="neutro", eventi=["comunione", "cresima"],
                  desc="Cuore con doppia cornice, nome al centro."),
    "fiore": dict(fn=fiore, nome="Fiore", tipo="neutro", eventi=["comunione", "cresima"],
                  desc="Margherita a dodici petali con nome e data nel cuore del fiore."),
}

def costruisci(chiave, nome, data, evento):
    base2d, decor2d, boxes, foro = MODELLI[chiave]["fn"]()
    testi = CrossSection()
    for kind, cx, cy, w, h in boxes:
        s = {"nome": nome, "data": data, "evento": evento}[kind]
        testi = testi + testo_2d(s, FONT_NOME if kind == "nome" else FONT_TESTO, cx, cy, w, h)
    ril2d = ((decor2d + testi) ^ base2d.offset(-0.4, R)) - foro.offset(1.0, R)
    base = estrudi(base2d, H_BASE)
    ril = estrudi(ril2d, H_RIL, H_BASE - 0.01)
    return base, ril, base2d, decor2d, boxes

def svg_path(cs):
    d = []
    for p in cs.to_polygons():
        p = np.asarray(p)
        d.append("M" + " L".join(f"{x:.2f} {-y:.2f}" for x, y in p) + "Z")
    return " ".join(d)

def salva_stl(m, path):
    import trimesh
    me = m.to_mesh()
    trimesh.Trimesh(np.asarray(me.vert_properties)[:, :3], np.asarray(me.tri_verts), process=False).export(path)

ESEMPI = {"colomba": ("Sofia", "12.05.2027", "Prima Comunione"), "calice": ("Leonardo", "09.05.2027", "Prima Comunione"),
          "croce": ("Giulia", "23.05.2027", "Cresima"), "albero": ("Tommaso", "30.05.2027", "Cresima"),
          "cuore": ("Aurora", "16.05.2027", "Prima Comunione"), "fiore": ("Martina", "06.06.2027", "Cresima")}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--modello"); ap.add_argument("--nome", default=""); ap.add_argument("--data", default="")
    ap.add_argument("--evento", default=""); ap.add_argument("--colore", default="oro"); ap.add_argument("--tutti", action="store_true")
    a = ap.parse_args()
    COLORI.update({"bianco": "#F4F4F0", "oro": "#C9A24A", "argento": "#B9BCC2", "rosa": "#E9A3B4", "azzurro": "#8EB8E0", "lilla": "#B9A3D9"})
    lavori = list(ESEMPI.items()) if a.tutti else [(a.modello, (a.nome, a.data, a.evento))]
    sito = {}
    for chiave, (nome, data, evento) in lavori:
        base, ril, base2d, decor2d, boxes = costruisci(chiave, nome, data, evento)
        b = base.bounding_box()
        print(f"{chiave:8s} {b[3]-b[0]:.1f} x {b[4]-b[1]:.1f} x {H_BASE + H_RIL:.1f} mm  volume {(base.volume()+ril.volume())/1000:.1f} cm3")
        nome_file = f"{chiave}_{nome or 'senza_nome'}".replace(" ", "_")
        colore = a.colore if a.colore in COLORI else "oro"
        scrivi_3mf(os.path.join(QUI, "stampa", nome_file + ".3mf"), [(chiave, [("base", "bianco", base), ("rilievo", colore, ril)], (0, 0))])
        salva_stl(base, os.path.join(QUI, "parti", f"{chiave}_base.stl")); salva_stl(ril, os.path.join(QUI, "parti", f"{chiave}_rilievo.stl"))
        info = MODELLI[chiave]
        bb = base2d.bounds()
        sito[chiave] = {"nome": info["nome"], "tipo": info["tipo"], "eventi": info["eventi"], "desc": info["desc"],
                        "misure": f"{b[3]-b[0]:.0f} × {b[4]-b[1]:.0f} × {H_BASE + H_RIL:.1f} mm",
                        "viewBox": [round(bb[0] - 2, 2), round(-bb[3] - 2, 2), round(bb[2] - bb[0] + 4, 2), round(bb[3] - bb[1] + 4, 2)],
                        "base": svg_path(base2d), "decor": svg_path(decor2d ^ base2d.offset(-0.4, R)),
                        "riquadri": [{"tipo": k, "x": cx, "y": -cy, "w": w, "h": h} for k, cx, cy, w, h in boxes],
                        "esempio": {"nome": nome, "data": data, "evento": evento}}
    if a.tutti:
        os.makedirs(os.path.join(QUI, "sito"), exist_ok=True)
        json.dump(sito, open(os.path.join(QUI, "sito", "modelli.json"), "w"), ensure_ascii=False)

if __name__ == "__main__":
    main()
