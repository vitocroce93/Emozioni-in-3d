#!/usr/bin/env python3
"""
Emozioni in 3D - Linea "Vasi geometrici".

STILI (tutti disegnati da noi):
  origami, spirale, stella, cristallo, origami_spirale, onda   -> costruiti ad anelli di triangoli piatti
  nido                                                         -> nido d'ape: esagoni in rilievo
  pietra                                                       -> pietra grezza: poche grandi facce piatte messe a caso

OGGETTI per ogni stile:
  vaso         ~ 13 cm, logo Emozioni in 3D inciso sotto il fondo
  portacandela ~ 5 cm, ci sta un lumino (Ø 39 mm) - usare lumini LED: il PLA non regge la fiamma
  portapenne   ~ 10 cm
  mini         ~ 7 cm, bomboniera: nome e data incisi su un pannello a rombo, logo sotto il fondo

Uso:
  python3 genera_vasi.py                                   -> tutti gli stili, tutti gli oggetti
  python3 genera_vasi.py --stili spirale,nido --oggetti mini --nome "Giulia" --data "12 · 05 · 2027"
"""
import argparse, os, sys
import numpy as np
from manifold3d import Manifold, Mesh, CrossSection, JoinType, OpType, FillRule
QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, "..", "..", "..", "strumenti"))
sys.path.insert(0, os.path.join(QUI, "..", "..", "pinup-cafe", "addobbi-natale"))
from marchio import logo_emozioni                      # noqa: E402
from genera_addobbi import scrivi_3mf, COLORI           # noqa: E402
R_ = JoinType.Round
FONT_NOME = "/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf"
FONT_DATA = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"

def bombato(u, base=0.78, pancia=1.0, bocca=0.84, dove=0.45):
    """profilo liscio: raggio relativo a quota u (0 = fondo, 1 = bocca)"""
    if u <= dove:
        t = u / dove; return base + (pancia - base) * np.sin(t * np.pi / 2)
    t = (u - dove) / (1 - dove); return pancia + (bocca - pancia) * (1 - np.cos(t * np.pi / 2))

# ------------------------------------------------------------------ stili ad anelli
# ogni funzione: (i, u, k, M, N, P) -> (fase in passi, raggio relativo di ogni punto); P = profilo(u)
def origami(i, u, k, M, N, P):
    """come la foto: file sfalsate di mezzo passo, alternate fuori / dentro -> rombi a punta"""
    piega = 1.0 if i in (0, N) else (1.10 if i % 2 else 0.94)
    return 0.5 * (i % 2), np.full(M, P * piega)

def spirale(i, u, k, M, N, P):
    """poligono che ruota salendo: le facce diventano nastri a spirale"""
    return i * 0.22, np.full(M, P)

def stella(i, u, k, M, N, P):
    """stella a 8 punte ritorta: costole profonde che girano attorno al vaso"""
    return i * 0.12, np.where(k % 2 == 0, 1.0, 0.74) * P

def cristallo(i, u, k, M, N, P):
    """poche facce grandi come una gemma"""
    return 0.5 * (i % 2), np.full(M, P)

def origami_spirale(i, u, k, M, N, P):
    """pieghe origami che girano: rombi disposti su una spirale"""
    piega = 1.0 if i in (0, N) else (1.09 if i % 2 else 0.95)
    return 0.5 * (i % 2) + i * 0.32, np.full(M, P * piega)

def onda(i, u, k, M, N, P):
    """costole verticali che salgono a zig-zag: girano a destra, poi a sinistra (2 onde in altezza)"""
    tri = 2 * abs((u * 2.0) % 1.0 - 0.5)          # onda triangolare 0..1
    return 1.3 * tri, np.where(k % 2 == 0, 1.0, 0.84) * P

#  nome: (funzione, M, N per 130 mm, profilo del vaso, colore render)
STILI = {
    "origami":         (origami,         14, 10, (0.86, 1.0, 0.90, 0.5),  "#EDEAE4"),
    "spirale":         (spirale,          9, 26, (0.74, 1.0, 0.80, 0.42), "#A9C3B0"),
    "stella":          (stella,          16, 30, (0.80, 1.0, 0.86, 0.5),  "#E8B4B8"),
    "cristallo":       (cristallo,        7,  6, (0.62, 1.0, 0.72, 0.5),  "#9FB7D1"),
    "origami_spirale": (origami_spirale, 12, 12, (0.80, 1.0, 0.86, 0.5),  "#E9D8A6"),
    "onda":            (onda,            20, 26, (0.84, 1.0, 0.88, 0.5),  "#C9B6D9"),
    "nido":            (None,             0,  0, None,                     "#F2C48D"),
    "pietra":          ("pietra",         0,  0, (0.66, 1.0, 0.56, 0.45), "#6E6760"),
}
#  oggetto: altezza, raggio, parete, fondo, profilo (None = quello dello stile)
OGGETTI = {
    "vaso":         (130.0, 42.0, 2.0, 2.4, None),
    "portacandela": (50.0,  36.0, 2.0, 2.4, (0.92, 1.0, 0.90, 0.5)),
    "portapenne":   (100.0, 38.0, 2.0, 2.4, (0.95, 1.0, 0.97, 0.5)),
    "mini":         (70.0,  24.0, 1.6, 1.8, None),
    # coprivasi per piantine grasse: il vasetto di plastica del vivaio entra dentro (si sfila per annaffiare)
    "fioriera":      (78.4, 46.0, 2.0, 2.4, (0.86, 1.0, 0.98, 0.6)),
    "fioriera_mini": (56.0, 31.0, 1.6, 1.8, (0.86, 1.0, 0.98, 0.6)),
}
# vasetti da vivaio: (Ø sopra, Ø sotto, altezza) in mm, più 1,5 mm di gioco sul raggio
VASETTI = {"fioriera": (85.0, 64.0, 72.0), "fioriera_mini": (55.0, 42.0, 50.0)}
GIOCO_VASETTO = 1.5

# ------------------------------------------------------------------ costruzione ad anelli
def guscio_anelli(funz, M, N, H, R, prof):
    verts, anelli, fasi = [], [], []
    k = np.arange(M)
    for i in range(N + 1):
        u = i / N
        fase, r = funz(i, u, k, M, N, bombato(u, *prof))
        a = (k + fase) / M * 2 * np.pi
        anelli.append(list(range(len(verts), len(verts) + M))); fasi.append(fase)
        verts += [(R * rr * np.cos(aa), R * rr * np.sin(aa), u * H) for rr, aa in zip(r, a)]
    c0 = len(verts); verts.append((0, 0, 0)); c1 = len(verts); verts.append((0, 0, H))
    tri = []
    for j in range(M):
        tri.append([c0, anelli[0][(j + 1) % M], anelli[0][j]])
        tri.append([c1, anelli[-1][j], anelli[-1][(j + 1) % M]])
    for i in range(N):
        A, B, d = anelli[i], anelli[i + 1], fasi[i + 1] - fasi[i]
        # B ruota di d passi rispetto ad A: riallineo gli indici di passi interi, resta -0.5 <= d <= 0.5
        s = int(np.floor(d + 1e-9)); d -= s
        if d > 0.5:
            s += 1; d -= 1
        B = [B[(j - s) % M] for j in range(M)]   # B'[j] = B[j - s]: ora B'[j] dista d passi da A[j]
        for j in range(M):
            j1 = (j + 1) % M
            if d >= 0:
                tri += [[A[j], A[j1], B[j]], [A[j1], B[j1], B[j]]]
            else:
                tri += [[A[j], B[j1], B[j]], [A[j], A[j1], B[j1]]]
    return manifold_da(verts, tri)

def manifold_da(verts, tri):
    V = np.array(verts, np.float32); F = np.array(tri, np.uint32)
    m = Manifold(Mesh(vert_properties=V, tri_verts=F))
    if m.status().name != "NoError" or m.volume() <= 0:
        m = Manifold(Mesh(vert_properties=V, tri_verts=F[:, ::-1].copy()))
    assert m.status().name == "NoError" and m.volume() > 0, m.status()
    return m

# ------------------------------------------------------------------ pietra grezza
def guscio_pietra(H, R, prof, tagli=28, seme=7):
    """come il vetro tagliato a mano: un uovo liscio (profilo del vaso) tagliato da piani messi a caso,
    che lasciano grandi facce piatte irregolari. Stesso seme = stessa pietra (un lotto di bomboniere tutte uguali)."""
    rng = np.random.default_rng(seme)
    pts = []
    for u in np.linspace(0, 1, 40):
        r = R * bombato(u, *prof)
        for a in np.linspace(0, 2 * np.pi, 72, endpoint=False):
            pts.append((r * np.cos(a), r * np.sin(a), u * H))
    P = np.array(pts)
    uovo = Manifold.hull_points(P.tolist())
    # direzioni dei tagli: sparse su tutta la superficie laterale (non sul fondo e sulla bocca, che restano piatti)
    g = np.pi * (3 - np.sqrt(5))
    tagli_m = []
    for i in range(tagli):
        zc = 0.82 - 1.64 * (i + 0.5) / tagli + rng.uniform(-0.06, 0.06)   # componente verticale della normale
        phi = i * g + rng.uniform(-0.35, 0.35)
        n = np.array([np.sqrt(1 - zc * zc) * np.cos(phi), np.sqrt(1 - zc * zc) * np.sin(phi), zc])
        c = P - np.array([0, 0, H / 2])
        d = (c @ n).max() * rng.uniform(0.88, 0.94)                          # quanto si taglia
        L = 4 * max(H, R)
        lama = Manifold.cube([L, L, L]).translate([-L / 2, -L / 2, 0])        # semispazio z > 0
        th = np.degrees(np.arccos(np.clip(n[2], -1, 1))); ph = np.degrees(np.arctan2(n[1], n[0]))
        tagli_m.append(lama.rotate([0, th, 0]).rotate([0, 0, ph]).translate((np.array([0, 0, H / 2]) + n * d).tolist()))
    return uovo - Manifold.batch_boolean(tagli_m, OpType.Add)

# ------------------------------------------------------------------ nido d'ape
def guscio_nido(H, R):
    """cilindro a 36 facce rivestito di esagoni a punta in rilievo, con fianchi a 45 gradi"""
    C = 12                                   # esagoni per giro
    w = 2 * np.pi * R / C                    # larghezza di un esagono (piatto-piatto) + fuga
    fuga = max(0.9, w * 0.06)
    s = (w - fuga) / np.sqrt(3)              # raggio dell'esagono (punta in alto: niente sbalzi)
    rilievo = min(2.4, s * 0.2)
    passo_z = 1.5 * (s + fuga / np.sqrt(3))
    corpo = Manifold.cylinder(H, R, R, 36)
    esa = CrossSection([np.array([(s * np.cos(j * np.pi / 3), s * np.sin(j * np.pi / 3)) for j in range(6)])])   # punta su X -> dopo la rotazione punta in alto
    piastra = Manifold.batch_hull([Manifold.extrude(esa, 0.01), Manifold.extrude(esa.offset(-rilievo, JoinType.Miter), 0.01).translate([0, 0, rilievo])])
    sag = R - np.sqrt(R ** 2 - (w / 2) ** 2) + 0.4      # quanto affonda nel cilindro per toccarlo ovunque
    piastra = piastra + Manifold.extrude(esa, sag).translate([0, 0, -sag])
    tessere = []
    for r_ in range(int(H / passo_z) + 2):
        z = r_ * passo_z
        for c in range(C):
            th = (c + 0.5 * (r_ % 2)) / C * 2 * np.pi
            t = piastra.rotate([0, 90, 0])                      # normale verso +X, punta verso +Z
            t = t.translate([R - 0.01, 0, z]).rotate([0, 0, np.degrees(th)])
            tessere.append(t)
    tutto = Manifold.batch_boolean([corpo] + tessere, OpType.Add)
    return tutto ^ Manifold.cube([4 * R, 4 * R, H]).translate([-2 * R, -2 * R, 0])

# ------------------------------------------------------------------ testo
def testo_2d(stringa, font, larg, alt):
    """testo centrato in un riquadro larg x alt mm, ridotto se non ci sta"""
    from PIL import Image, ImageDraw, ImageFont
    import cv2
    PX = 24.0
    f = ImageFont.truetype(font, int(alt * PX * 1.35))
    x0, y0, x1, y1 = f.getbbox(stringa)
    img = Image.new("L", (x1 - x0 + 20, y1 - y0 + 20), 0)
    ImageDraw.Draw(img).text((10 - x0, 10 - y0), stringa, font=f, fill=255)
    m = (np.array(img) > 127).astype(np.uint8)
    cnts, _ = cv2.findContours(m, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
    hh, ww = m.shape
    polys = [np.column_stack([(c[:, 0, 0] - ww / 2), (hh / 2 - c[:, 0, 1])]).astype(float)
             for c in (cv2.approxPolyDP(c, 0.8, True) for c in cnts) if len(c) >= 3]
    cs = CrossSection(polys, FillRule.EvenOdd)
    b = cs.bounds(); sc = min(larg / (b[2] - b[0]), alt / (b[3] - b[1]))
    return cs.translate([-(b[0] + b[2]) / 2, -(b[1] + b[3]) / 2]).scale([sc, sc])

# ------------------------------------------------------------------ oggetto finito
def costruisci(stile, oggetto, nome="", data="", vuoto=False, R=None):
    H, R0, parete, fondo, prof_ogg = OGGETTI[oggetto]
    R = R or R0
    funz, M, N0, prof_stile, _ = STILI[stile]
    if funz is None:
        est = guscio_nido(H, R * 0.9)
    elif funz == "pietra":
        est = guscio_pietra(H, R, prof_ogg or prof_stile)
    else:
        prof = prof_ogg or prof_stile
        N = max(3, int(round(N0 * (H / 130.0) * (42.0 / R))))
        est = guscio_anelli(funz, M, N, H, R, prof)
    if funz is None:
        # nido d'ape: dentro è un cilindro liscio (le tessere sono solo fuori)
        r_in = R * 0.9 - max(1.2, parete - 0.6)   # tra le tessere resta almeno 1,2 mm, sotto le tessere molto di più
        cav = Manifold.cylinder(H - fondo + 10, r_in, r_in, 72).translate([0, 0, fondo])
    else:
        # cavità: per ogni fetta di 1 mm, la sezione esterna rientrata della parete
        fette = []
        for z in np.arange(fondo, H, 1.0):
            sez = est.slice(min(z + 0.5, H - 0.01)).offset(-parete, JoinType.Miter)
            fette.append(Manifold.extrude(sez, 10.0 if z + 1.0 >= H else 1.01).translate([0, 0, z]))
        cav = Manifold.batch_boolean(fette, OpType.Add)

    if oggetto in ("mini", "fioriera_mini", "vaso", "portapenne") and (nome or data):
        k = 1.0 if oggetto in ("mini", "fioriera_mini") else 1.45    # sui pezzi grandi scritta e pannello più grandi
        est, cav, inc_testo = pannello_nome(est, cav, H, parete, nome, data, k)
        if vuoto:   # solo il pannello, senza scritta (per le anteprime del sito)
            inc_testo = Manifold()
    else:
        inc_testo = Manifold()

    # logo sotto il fondo, specchiato perché si legga girando l'oggetto; largo quanto il fondo permette
    fondo_sez = est.slice(0.1).offset(-3.0, R_)
    larg = 60.0      # solo il cuore con la V, il più grande che il fondo permette
    while larg > 18 and (logo_emozioni(larg).offset(1.0, R_) - fondo_sez).area() > 0.5:
        larg -= 1.0
    prof = min(1.0, fondo - 0.9)          # inciso a fondo (1 mm) perché si legga anche sul piatto ruvido
    inc = Manifold.extrude(logo_emozioni(larg).mirror([1, 0]), prof + 0.01).translate([0, 0, -0.01])
    if os.environ.get("DEBUG_PANNELLO"):
        print("marchio sotto: largo", larg, "mm, profondo", prof, "mm")
    v = est - cav - inc - inc_testo
    pezzi = v.decompose()
    if len(pezzi) > 1:
        v = max(pezzi, key=lambda p: p.volume())
    return v

def entra_vasetto(v, oggetto):
    """il vasetto del vivaio (tronco di cono) sta tutto nel vuoto interno?"""
    dt, db, h = VASETTI[oggetto]; fondo = OGGETTI[oggetto][3]
    for z in np.arange(fondo + 0.3, fondo + h, 1.0):
        r = db / 2 + (dt - db) / 2 * (z - fondo) / h + GIOCO_VASETTO
        if (CrossSection.circle(r, 72) ^ v.slice(z)).area() > 0.3:
            return False
    return True

def costruisci_adatto(stile, oggetto, nome="", data="", vuoto=False):
    """per i coprivasi allarga il raggio finché il vasetto entra"""
    if oggetto not in VASETTI:
        return costruisci(stile, oggetto, nome, data, vuoto)
    R = OGGETTI[oggetto][1] * (0.9 if stile != "nido" else 0.95)
    while True:
        v = costruisci(stile, oggetto, nome, data, vuoto, R)
        if entra_vasetto(v, oggetto):
            return v
        R += 1.0

def pannello_nome(est, cav, H, parete, nome, data, k=1.0):
    """pannello a rombo incassato sul fianco +X con nome e data incisi (come sul vaso a cuore)"""
    ZC = H * 0.5
    pts = np.vstack(est.slice(ZC).to_polygons())
    ang = np.arctan2(pts[:, 1], pts[:, 0])
    vicino = np.abs(ang) < 0.5
    x_max = pts[vicino, 0].max()
    righe = []
    for riga in (nome.split("|") if nome else []):        # "|" va a capo: "Greta|e Cloè"
        righe.append(testo_2d(riga.strip(), FONT_NOME, 26.0 * k, 7.0 * k))
    if data:
        righe.append(testo_2d(data, FONT_DATA, 22.0 * k, 3.6 * k))
    testo = CrossSection()
    y = 0.0
    alt = [r.bounds()[3] - r.bounds()[1] for r in righe]
    tot = sum(alt) + 2.0 * k * (len(righe) - 1)
    y = tot / 2
    for r, h in zip(righe, alt):
        testo = testo + r.translate([0, y - h / 2]); y -= h + 2.0 * k
    b = testo.bounds()
    mg = 2.5 if k <= 1.0 else 6.0            # sui pezzi grandi più margine: le pareti del pannello non coprono le lettere ai lati
    hw, hh = (b[2] - b[0]) / 2 + mg, (b[3] - b[1]) / 2 + 2.5
    rombo = CrossSection([np.array([(-hw - hh * 0.45, 0), (-hw, -hh), (hw, -hh), (hw + hh * 0.45, 0), (hw, hh), (-hw, hh)])])
    def faccia(xp):
        t = est ^ Manifold.cube([0.2, 400, 400]).translate([xp - 0.1, -200, -200])
        return t.translate([-xp, 0, -ZC]).rotate([0, 0, -90]).rotate([-90, 0, 0]).project()
    X = x_max - 1.0
    while (testo.offset(mg - 1.3, R_) - faccia(X)).area() > 0.3 and x_max - X < 13:
        X -= 0.4
    if os.environ.get("DEBUG_PANNELLO"):
        print("pannello: profondità", round(x_max - X, 1), "testo fuori faccia mm²", round((testo.offset(1.2, R_) - faccia(X)).area(), 1), "larghezza testo", round(b[2]-b[0], 1))
    prisma = Manifold.batch_hull([Manifold.extrude(rombo, 0.01), Manifold.extrude(rombo.offset(12, JoinType.Miter), 0.01).translate([0, 0, 12])])
    est = est - prisma.rotate([90, 0, 90]).translate([X, 0, ZC])
    inc = Manifold.extrude(testo, 0.6 + 0.01).rotate([90, 0, 90]).translate([X - 0.6, 0, ZC])
    cav = cav - Manifold.extrude(rombo.offset(14.0, R_), 60).rotate([90, 0, 90]).translate([X - parete - 0.6, 0, ZC])
    return est, cav, inc

def salva(nome_file, v):
    import trimesh
    os.makedirs(os.path.join(QUI, "parti"), exist_ok=True); os.makedirs(os.path.join(QUI, "stampa"), exist_ok=True)
    me = v.to_mesh()
    tm = trimesh.Trimesh(np.asarray(me.vert_properties)[:, :3], np.asarray(me.tri_verts), process=False)
    tm.export(os.path.join(QUI, "parti", f"{nome_file}.stl"))
    COLORI.update({"bianco": "#F4F4F0"})
    scrivi_3mf(os.path.join(QUI, "stampa", f"{nome_file}.3mf"), [(nome_file, [("pezzo", "bianco", v)], (0, 0))])
    return tm.is_watertight

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stili", default=",".join(STILI))
    ap.add_argument("--oggetti", default=",".join(OGGETTI))
    ap.add_argument("--nome", default="Giulia")
    ap.add_argument("--data", default="12 · 05 · 2027")
    ap.add_argument("--file", default="", help="suffisso del nome file, es. greta_cloe → vaso_<stile>_greta_cloe")
    ap.add_argument("--vuoto", action="store_true", help="pannello dei mini senza scritta, salvato come mini_vuoto_<stile> (anteprime sito)")
    a = ap.parse_args()
    for ogg in a.oggetti.split(","):
        for st in a.stili.split(","):
            v = costruisci_adatto(st, ogg, a.nome, a.data, a.vuoto)
            nf = f"{ogg}_vuoto_{st}" if a.vuoto else f"{ogg}_{st}" + (f"_{a.file}" if a.file else "")
            ok = salva(nf, v); bb = v.bounding_box()
            print(f"{nf:26s} {bb[3]-bb[0]:.0f} x {bb[4]-bb[1]:.0f} x {bb[5]-bb[2]:.0f} mm | {v.volume()*1.24/1000:.0f} g PLA | chiuso {ok}", flush=True)
