#!/usr/bin/env python3
"""
Emozioni in 3D - Bomboniere per il primo compleanno (tutto disegnato da noi).

  torta     tortina portaconfetti Ø 60 mm: base rosa con glassa che cola e nome,
            coperchio bianco con ciuffi di panna e candelina a forma di "1"
  cubo      cubetto dei giochi 46 mm: lettere e disegni in rilievo sulle facce, nome sul coperchio
  orsetto   orsetto portaconfetti: la testa è il coperchio, il bavaglino porta il nome,
            in mano tiene un palloncino a forma di "1" (pezzo a parte, si infila nella zampa)
  calamita  palloncino calamita 46 x 70 mm con "1" e nome, magnete Ø 10 x 2 incollato dietro

I colori sono quattro al massimo per pezzo (AMS): rosa, bianco, giallo, lilla (l'orsetto usa il nero al posto del lilla).

Uso:
  python3 genera.py --nome "Martina"
  python3 genera.py --nome "Martina" --oggetti torta,calamita --data "14 · 03 · 2027"
"""
import argparse, json, os, sys
import numpy as np
from manifold3d import Manifold, CrossSection, JoinType, OpType, set_circular_segments
QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, "..", "vasi-geometrici"))
from genera_vasi import testo_2d, logo_emozioni, scrivi_3mf, COLORI   # noqa: E402
from marchio import incidi_marchio   # noqa: E402

set_circular_segments(96)
R_ = JoinType.Round
FONT = os.path.join(QUI, "font", "Fredoka-SemiBold.woff")
COLORI.update({"rosa": "#EDB5C0", "bianco": "#F6F3EE", "giallo": "#F5D372", "lilla": "#C9B3DE", "nero": "#2A2426"})
GIOCO = 0.25          # gioco tra collarino e scanalatura del coperchio, per lato
FUORI = 0.8           # quanto sporgono scritte e decorazioni

# ------------------------------------------------------------------ utilità
def scritta_2d(s, larg, alt):
    """come testo_2d, ma con la scritta vuota restituisce una forma vuota (anteprime del sito senza nome)"""
    return testo_2d(s, FONT, larg, alt) if s.strip() else CrossSection()

def cima_cifra(cs, h, in_basso=False):
    """x del centro del tratto più grande in cima (o in fondo) a una cifra appoggiata a y=0:
    in cima va lo stoppino con la fiamma, in fondo il tenone (nel "4" sono in punti diversi)"""
    fascia = CrossSection.square([200.0, 1.2]).translate([-100.0, 0.0 if in_basso else h - 1.2])
    pezzi = (cs ^ fascia).decompose()
    b = max(pezzi, key=lambda q: q.area()).bounds()
    return (b[0] + b[2]) / 2

def cerchio(r, c=(0, 0)):
    return CrossSection.circle(r).translate(c)

def ellissoide(rx, ry, rz, c=(0, 0, 0)):
    return Manifold.sphere(1.0, 96).scale([rx, ry, rz]).translate(c)

def scatola(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])

def prisma_frontale(cs, L=200.0):
    """forma 2D disegnata sul piano XZ (x a destra, y del disegno = altezza z), allungata lungo Y"""
    if cs.is_empty():
        return Manifold()
    return Manifold.extrude(cs, L).rotate([90, 0, 0]).translate([0, L / 2, 0])

def cuore(larg):
    a = larg * 0.26
    punta = cerchio(0.6, (0, -larg * 0.48))
    cs = CrossSection.batch_hull([cerchio(a, (-a * 0.95, 0)), punta]) + CrossSection.batch_hull([cerchio(a, (a * 0.95, 0)), punta])
    b = cs.bounds()
    return cs.translate([0, -(b[1] + b[3]) / 2])

def stella(r, punte=5, rientro=0.48):
    ang = np.pi / 2 + np.arange(2 * punte) * np.pi / punte
    rr = np.where(np.arange(2 * punte) % 2 == 0, r, r * rientro)
    return CrossSection([np.column_stack([rr * np.cos(ang), rr * np.sin(ang)])]).offset(-1.0, R_).offset(1.0, R_)

def logo_sotto(sezione_fondo, larg=50.0, prof=0.8):
    """logo inciso sotto il fondo, specchiato, largo quanto il fondo permette"""
    while larg > 16 and (logo_emozioni(larg).offset(1.0, R_) - sezione_fondo.offset(-2.5, R_)).area() > 0.5:
        larg -= 1.0
    return Manifold.extrude(logo_emozioni(larg).mirror([1, 0]), prof + 0.01).translate([0, 0, -0.01])

def quadrato_tondo(lato, r):
    return CrossSection.square([lato - 2 * r, lato - 2 * r], True).offset(r, R_)

def collarino_e_scanalatura(sez_interna, h=3.0, spess=1.0):
    """collarino che sale dal bordo della base, e la scanalatura (più larga) da togliere al coperchio"""
    col = Manifold.extrude(sez_interna.offset(spess, R_) - sez_interna, h)
    scan = Manifold.extrude(sez_interna.offset(spess + GIOCO, R_) - sez_interna.offset(-GIOCO, R_), h + 0.4).translate([0, 0, -0.01])
    return col, scan

def unico(m):
    """tiene il pezzo più grande (scarta briciole sotto il decimo di mm³)"""
    p = [q for q in m.decompose() if q.volume() > 0.1]
    return max(p, key=lambda q: q.volume()) if p else m

# ------------------------------------------------------------------ 1. tortina
def torta(nome, numero="1"):
    R, H, parete, fondo = 30.0, 30.0, 2.0, 1.6
    corpo = Manifold.cylinder(H, R, R, 128)
    vuoto = Manifold.cylinder(H, R - parete, R - parete, 128).translate([0, 0, fondo])
    sez_in = cerchio(R - parete)
    col, scan = collarino_e_scanalatura(sez_in)
    base = corpo - vuoto + col.translate([0, 0, H]) - logo_sotto(cerchio(R))

    guscio = Manifold.cylinder(H, R + FUORI, R + FUORI, 128) - Manifold.cylinder(H + 1, R, R, 128).translate([0, 0, -0.5])
    # glassa: fascia in cima + gocce di lunghezze diverse (più corte davanti, dove c'è il nome)
    glassa = [guscio ^ scatola(-50, 50, -50, 50, H - 3.2, H)]
    lunghe = [11, 7, 13, 8, 12, 6, 10, 13, 7, 11, 9, 12]
    for i, L in enumerate(lunghe):
        ang = i * 30.0 + 15.0
        davanti = abs(((ang - 270.0) + 180.0) % 360.0 - 180.0) < 70.0
        L = min(L, 9.0) if davanti else L
        w = 3.4 + (i % 3) * 0.6
        goccia = CrossSection.batch_hull([cerchio(w, (0, H - L)), CrossSection.square([2 * w + 1.2, 0.1], True).translate([0, H - 2.0])])
        g = prisma_frontale(goccia) ^ guscio ^ scatola(-60, 60, -60, 0, 0, H)
        glassa.append(g.rotate([0, 0, ang + 90.0]))
    glassa = Manifold.batch_boolean(glassa, OpType.Add)
    testo = scritta_2d(nome, 38.0, 9.5).translate([0, 10.0])
    scritta = prisma_frontale(testo) ^ guscio ^ scatola(-60, 60, -60, 0, 0, H)
    glassa = glassa - scritta

    # coperchio: disco di glassa con bordo arrotondato, scanalatura sotto
    T = 6.5
    disco = Manifold.batch_hull([Manifold.cylinder(T - 1.6, R + FUORI, R + FUORI, 128),
                                 Manifold.cylinder(T, R - 1.0, R - 1.0, 128)])
    coperchio = disco - scan
    # ciuffi di panna lungo il bordo
    ciuffi = []
    for i in range(10):
        a = np.radians(i * 36.0)
        c = (np.cos(a) * (R - 5.5), np.sin(a) * (R - 5.5))
        ciuffo = Manifold.batch_hull([Manifold.cylinder(0.1, 4.0, 4.0, 48).translate([c[0], c[1], T - 0.6]),
                                      ellissoide(3.6, 3.6, 2.6, (c[0], c[1], T + 2.0)),
                                      Manifold.sphere(0.6, 16).translate([c[0], c[1], T + 5.6])])
        ciuffi.append(ciuffo)
    ciuffi = Manifold.batch_boolean(ciuffi, OpType.Add)
    # candelina a forma di numero (l'età) con piattino e fiammella
    uno = testo_2d(numero, FONT, 30.0, 17.0)
    b = uno.bounds()
    uno = uno.translate([0, -b[1]])                                 # appoggiato a y=0
    candela = (Manifold.extrude(uno, 4.0).rotate([90, 0, 0]).translate([0, 2.0, T + 1.3])   # entra 0,3 mm nel piattino
               + Manifold.cylinder(1.8, 5.5, 5.0, 64).translate([0, 0, T - 0.2]))
    cima = T + 1.3 + (b[3] - b[1])
    x_stelo = cima_cifra(uno, (b[3] - b[1]))                               # stoppino sul punto più alto della cifra
    fiamma_2d = CrossSection.batch_hull([cerchio(2.6, (0, 2.6)), cerchio(0.5, (0, 8.2))])
    fiamma = Manifold.extrude(fiamma_2d, 3.0).rotate([90, 0, 0]).translate([x_stelo, 1.5, cima - 0.8])
    stoppino = Manifold.cylinder(1.4, 0.6, 0.6, 16).translate([x_stelo, 0, cima - 0.3])
    candela = candela + stoppino
    return {
        "base": [("torta", "rosa", unico(base)), ("glassa", "bianco", glassa), ("nome", "bianco", scritta)],
        "coperchio": [("glassa", "bianco", coperchio - candela), ("panna", "rosa", ciuffi - coperchio),
                      ("candelina", "lilla", candela - fiamma), ("fiamma", "giallo", fiamma)],
        "monta": {"coperchio": [0, 0, H]},
    }

# ------------------------------------------------------------------ 2. cubetto
def cubo(nome, numero="1", iniziale=None):
    S, Hb, Tl, parete, fondo, rs = 46.0, 39.0, 7.0, 2.0, 1.6, 4.0
    sez = quadrato_tondo(S, rs)
    sez_in = sez.offset(-parete, R_)
    corpo = Manifold.extrude(sez, Hb)
    vuoto = Manifold.extrude(sez_in, Hb).translate([0, 0, fondo])
    col, scan = collarino_e_scanalatura(sez_in)
    # pannelli incassati sulle 4 facce, con un disegno in rilievo diverso su ognuna
    PW, PH, inc = 34.0, 29.0, 0.6
    zc = Hb / 2 + 0.5
    pannello = scatola(-PW / 2, PW / 2, -S / 2 - 1, -S / 2 + inc, zc - PH / 2, zc + PH / 2)
    lastra = scatola(-PW / 2, PW / 2, -S / 2 - FUORI, -S / 2 + inc + 0.01, zc - PH / 2, zc + PH / 2)
    ini = nome.strip()[:1].upper() if iniziale is None else iniziale
    disegni = [("iniziale", "rosa", scritta_2d(ini, 26.0, 21.0)),
               ("stella", "lilla", stella(13.0)),
               ("cuore", "rosa", cuore(23.0)),
               ("numero", "giallo", testo_2d(numero, FONT, 26.0, 22.0))]
    base = corpo - vuoto
    rilievi = []
    for k, (n, c, cs) in enumerate(disegni):
        rot = -90.0 * k                  # davanti, sinistra, dietro, destra
        base = base - pannello.rotate([0, 0, rot])
        rilievi.append((n, c, (prisma_frontale(cs.translate([0, zc])) ^ lastra).rotate([0, 0, rot])))
    base = base + col.translate([0, 0, Hb]) - logo_sotto(sez)

    # coperchio: bordi in alto smussati, scanalatura sotto, nome sopra
    coperchio = Manifold.batch_hull([Manifold.extrude(sez, Tl - 1.2), Manifold.extrude(sez.offset(-1.2, R_), Tl)]) - scan
    testo = scritta_2d(nome, 38.0, 11.0)
    scritta = Manifold.extrude(testo, FUORI).translate([0, 0, Tl]) if not testo.is_empty() else Manifold()
    cuoricino = Manifold.extrude(cuore(7.0).translate([0, -12.5]), FUORI).translate([0, 0, Tl])
    return {
        "base": [("cubo", "bianco", unico(base))] + [(n, c, m) for n, c, m in rilievi],
        "coperchio": [("coperchio", "bianco", coperchio), ("nome", "rosa", scritta), ("cuoricino", "lilla", cuoricino)],
        "monta": {"coperchio": [0, 0, Hb]},
    }

# ------------------------------------------------------------------ 3. orsetto
def orsetto(nome, numero="1", scala=1.1):
    s = scala
    # corpo seduto: ellissoide tagliato sotto (piano) e sopra (collo)
    RX, RY, RZ, ZC, ZN, parete, fondo = 23.0, 21.0, 26.0, 22.0, 40.0, 2.0, 1.6
    pancia = ellissoide(RX, RY, RZ, (0, 0, ZC))
    gambe = [ellissoide(8.5, 11.5, 7.5, (sx * 11.0, -14.0, 7.0)) for sx in (-1, 1)]
    zampe = []
    for sx in (-1, 1):
        zampe.append(Manifold.batch_hull([Manifold.sphere(6.0, 48).translate([sx * 18.5, -5.0, 33.0]),
                                          Manifold.sphere(6.3, 48).translate([sx * 17.5, -15.5, 17.5])]))
    corpo = Manifold.batch_boolean([pancia] + gambe + zampe, OpType.Add) ^ scatola(-60, 60, -60, 60, 0, ZN)
    vuoto = ellissoide(RX - parete, RY - parete, RZ - parete, (0, 0, ZC)) ^ scatola(-60, 60, -60, 60, fondo, ZN + 1)
    r_bocca = (RX - parete) * np.sqrt(1 - ((ZN - ZC) / (RZ - parete)) ** 2)
    col, scan = collarino_e_scanalatura(cerchio(r_bocca))
    # fessura inclinata nella zampa destra (a sinistra guardandolo) per il bastoncino del palloncino
    P, incl = np.array([17.5, -15.5, 17.5]), 15.0
    fessura = scatola(-1.7, 1.7, -1.2, 1.2, -4.0, 60.0).rotate([0, incl, 0]).translate(P.tolist())
    base = corpo - vuoto + col.translate([0, 0, ZN]) - fessura
    base = base - logo_sotto(base.slice(0.2), 40.0)

    # bavaglino con il nome, sulla pancia tra le zampe
    fuori1 = ellissoide(RX + 1.0, RY + 1.0, RZ + 1.0, (0, 0, ZC))
    fuori2 = ellissoide(RX + 1.7, RY + 1.7, RZ + 1.7, (0, 0, ZC))
    sagoma = CrossSection.batch_hull([CrossSection.circle(1.0).scale([13.5, 10.0]).translate([0, 23.0]),
                                      CrossSection.circle(1.0).scale([8.0, 3.5]).translate([0, 34.0])])
    davanti = scatola(-60, 60, -60, 0, 0, ZN)
    ingombri = Manifold.batch_boolean(zampe + gambe, OpType.Add)
    bavaglino = (prisma_frontale(sagoma) ^ (fuori1 - pancia) ^ davanti) - ingombri
    testo = scritta_2d(nome, 21.0, 6.5).translate([0, 24.0])
    scritta = (prisma_frontale(testo) ^ (fuori2 - fuori1) ^ davanti) - ingombri

    # testa = coperchio: sfera tagliata sotto, orecchie, muso, occhi e naso
    RT, ZT = 19.0, 8.5                       # raggio e altezza del centro sopra il taglio
    testa = Manifold.sphere(RT, 96).translate([0, 0, ZT])
    orecchie = [ellissoide(7.0, 4.0, 7.0, (sx * 13.5, 1.0, ZT + 13.5)) for sx in (-1, 1)]
    dentro_orecchie = [ellissoide(4.2, 1.4, 4.2, (sx * 13.6, -2.6, ZT + 13.2)) for sx in (-1, 1)]
    muso_e = ellissoide(8.5, 6.5, 6.5, (0, -14.5, ZT - 3.0))
    muso = Manifold.batch_hull([muso_e, ellissoide(7.0, 5.0, 4.0, (0, -9.0, ZT - 9.0))])   # mento a 45°: niente supporti
    naso = ellissoide(3.4, 2.4, 2.4, (0, -20.6, ZT - 1.4))
    occhi = [Manifold.sphere(2.3, 32).translate([sx * 7.0, -16.4, ZT + 4.5]) for sx in (-1, 1)]
    neri = Manifold.batch_boolean([naso] + occhi, OpType.Add)
    rosa_t = Manifold.batch_boolean([testa] + orecchie, OpType.Add)
    taglio = scatola(-60, 60, -60, 60, 0, 80)
    bianchi_t = Manifold.batch_boolean([muso] + dentro_orecchie, OpType.Add)
    teste = {
        "testa": ("rosa", (rosa_t - bianchi_t - neri) ^ taglio),
        "muso": ("bianco", (bianchi_t - neri) ^ taglio),
        "occhi_naso": ("nero", neri ^ taglio),
    }
    teste = {k: (c, m - scan) for k, (c, m) in teste.items()}

    # palloncino a forma di numero: stampato in piano, poi si infila nella zampa
    uno = testo_2d(numero, FONT, 30.0, 26.0)
    gonfio = uno.offset(2.6, R_)
    b = gonfio.bounds()
    nodo = CrossSection([np.array([[-2.6, 0.0], [2.6, 0.0], [0.0, 3.4]])]).offset(0.6, R_).translate([0, b[1] - 2.6])
    L = 52.0
    bastone = CrossSection.square([3.0, L], True).translate([0, b[1] - 2.6 - L / 2 + 0.5])
    sp = 4.0
    pall = (Manifold.extrude(gonfio + nodo, sp)
            + Manifold.extrude(bastone, 2.0))
    lucido = Manifold.extrude(uno.offset(-0.9, R_), 0.6).translate([0, 0, sp])
    piede = b[1] - 2.6 - L + 0.5                         # punta del bastoncino (y nel piano di stampa)

    out = {
        "base": [("corpo", "rosa", unico(base - bavaglino - scritta)), ("bavaglino", "bianco", bavaglino - scritta),
                 ("nome", "rosa", scritta)],
        "coperchio": [(k, c, m) for k, (c, m) in teste.items()],
        "palloncino": [("palloncino", "giallo", pall), ("riflesso", "bianco", lucido)],
    }
    # in scala
    out = {k: [(n, c, m.scale([s, s, s])) for n, c, m in v] for k, v in out.items()}
    # posizione dei pezzi montati (per le immagini): il palloncino in piedi, inclinato, con il bastone nella fessura
    out["monta"] = {"coperchio": [0, 0, ZN * s],
                    "palloncino": {"ruota": [[90, 0, 0], [0, incl, 0]],
                                   "piede": [0, piede * s, 1.0 * s],
                                   "va_in": ((P + np.array([np.sin(np.radians(incl)), 0, np.cos(np.radians(incl))]) * -3.0) * s).tolist()}}
    return out

# ------------------------------------------------------------------ 4. calamita
def calamita(nome, data="", numero="1"):
    RX, RY, T = 23.0, 26.0, 3.2
    pall = CrossSection.circle(1.0).scale([RX, RY]).translate([0, 0])
    nodo = CrossSection([np.array([[-3.2, 0.0], [3.2, 0.0], [0.0, 4.2]])]).offset(0.8, R_).translate([0, -RY - 3.4])
    # filo arricciato
    t = np.linspace(0, 1, 160)
    xs = 3.2 * np.sin(t * 3 * np.pi); ys = -RY - 3.6 - t * 17.0
    filo = CrossSection.batch_hull([cerchio(0.9, (xs[0], ys[0])), cerchio(0.9, (xs[1], ys[1]))])
    for i in range(1, len(t) - 1):
        filo = filo + CrossSection.batch_hull([cerchio(0.9, (xs[i], ys[i])), cerchio(0.9, (xs[i + 1], ys[i + 1]))])
    sagoma = pall + nodo + filo
    lastra = Manifold.extrude(sagoma, T)
    magnete = Manifold.cylinder(2.2, 5.15, 5.15, 64).translate([0, 2.0, -0.01])
    lastra = lastra - magnete
    # marchio sul retro, sotto il magnete
    lastra = incidi_marchio(lastra, pall, 24.0, 16.0, prof=0.4, evita=cerchio(5.15, (0, 2.0)), vicino=(0, -14.0))
    uno = testo_2d(numero, FONT, 26.0, 23.0).translate([0, 9.0])
    nome_cs = scritta_2d(nome, 34.0, 8.0).translate([0, -8.5])
    scritte = [uno, nome_cs]
    if data:
        scritte.append(testo_2d(data, FONT, 26.0, 4.0).translate([0, -17.0]))
    # riflesso: un arco in alto a sinistra
    ang = np.radians(np.linspace(122, 168, 24))
    pt = [cerchio(1.1, ((RX - 5.0) * np.cos(t), (RY - 5.0) * np.sin(t))) for t in ang]
    riflesso = CrossSection.batch_boolean([CrossSection.batch_hull([p, q]) for p, q in zip(pt, pt[1:])], OpType.Add)
    sopra = Manifold.extrude(CrossSection.batch_boolean(scritte + [riflesso], OpType.Add), FUORI).translate([0, 0, T])
    return {"calamita": [("palloncino", "rosa", lastra), ("scritte", "bianco", sopra)]}

# ------------------------------------------------------------------ uscita
OGGETTI = {"torta": torta, "cubo": cubo, "orsetto": orsetto, "calamita": calamita}

def salva_stl(m, percorso):
    import trimesh
    me = m.to_mesh()
    tm = trimesh.Trimesh(np.asarray(me.vert_properties)[:, :3], np.asarray(me.tri_verts), process=False)
    tm.export(percorso)
    return tm

def disposti(m, ruote, piede, va_in):
    for r in ruote:
        m = m.rotate(r)
    p = Manifold.sphere(0.01, 8).translate(piede)
    for r in ruote:
        p = p.rotate(r)
    b = p.bounding_box(); c = np.array([(b[0] + b[3]) / 2, (b[1] + b[4]) / 2, (b[2] + b[5]) / 2])
    return m.translate((np.array(va_in) - c).tolist())

def genera(ogg, nome, data, cartella, numero="1", iniziale=None):
    fn = OGGETTI[ogg]
    if ogg == "calamita":
        pezzi = fn(nome, data, numero)
    elif ogg == "cubo":
        pezzi = fn(nome, numero, iniziale)
    else:
        pezzi = fn(nome, numero)
    # le parti vuote (per esempio il nome lasciato in bianco) si tolgono
    pezzi = {k: ([p for p in v if p[2].volume() > 0.001] if isinstance(v, list) else v) for k, v in pezzi.items()}
    monta = pezzi.pop("monta", {})
    os.makedirs(os.path.join(cartella, "parti"), exist_ok=True); os.makedirs(os.path.join(cartella, "stampa"), exist_ok=True)
    scena, rapporto, x = [], {}, 0.0
    oggetti_3mf = []
    for nome_pezzo, parti in pezzi.items():
        # il pezzo principale (il primo) cede alle decorazioni le briciole dove si toccano
        if len(parti) > 1:
            resto = Manifold.batch_boolean([p[2] for p in parti[1:]], OpType.Add)
            parti = [(parti[0][0], parti[0][1], unico(parti[0][2] - resto))] + parti[1:]
        # controlli: parti senza sovrapposizioni, pezzo tutto attaccato
        for i in range(len(parti)):
            for j in range(i + 1, len(parti)):
                v = (parti[i][2] ^ parti[j][2]).volume()
                assert v < 0.05, f"{ogg}/{nome_pezzo}: {parti[i][0]} e {parti[j][0]} si sovrappongono ({v:.2f} mm³)"
        tutto = Manifold.batch_boolean([p[2] for p in parti], OpType.Add)
        n_pezzi = len([q for q in tutto.decompose() if q.volume() > 0.5])
        b = tutto.bounding_box()
        rapporto[nome_pezzo] = {"misure_mm": [round(b[3] - b[0], 1), round(b[4] - b[1], 1), round(b[5] - b[2], 1)],
                                "volume_cm3": round(tutto.volume() / 1000, 1), "pezzi_staccati": n_pezzi,
                                "colori": sorted({c for _, c, _ in parti})}
        assert n_pezzi == 1, f"{ogg}/{nome_pezzo}: {n_pezzi} pezzi staccati"
        # file di stampa: ogni pezzo nella sua posizione di stampa, uno accanto all'altro
        oggetti_3mf.append((f"{ogg}_{nome_pezzo}", [(n, c, m.translate([-b[0], -b[1], -b[2]])) for n, c, m in parti], (x, 0)))
        x += (b[3] - b[0]) + 8
        # parti per le immagini, montate
        pos = monta.get(nome_pezzo, [0, 0, 0])
        for n, c, m in parti:
            if isinstance(pos, dict):
                m2 = disposti(m, pos["ruota"], pos["piede"], pos["va_in"])
            else:
                m2 = m.translate(pos)
            f = os.path.join(cartella, "parti", f"{ogg}_{nome_pezzo}_{n}.stl")
            salva_stl(m2, f)
            scena.append({"stl": f, "colore": COLORI[c]})
    scrivi_3mf(os.path.join(cartella, "stampa", f"{ogg}.3mf"), oggetti_3mf)
    json.dump(scena, open(os.path.join(cartella, "parti", f"{ogg}_scena.json"), "w"), indent=1)
    return rapporto

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--nome", default="Martina")
    ap.add_argument("--data", default="")
    ap.add_argument("--numero", default="1", help="l'età: 1, 2, 3...")
    ap.add_argument("--iniziale", default=None, help="lettera sulla faccia del cubetto (di solito l'iniziale del nome)")
    ap.add_argument("--oggetti", default=",".join(OGGETTI))
    ap.add_argument("--cartella", default=QUI)
    a = ap.parse_args()
    for o in a.oggetti.split(","):
        print(o, json.dumps(genera(o, a.nome, a.data, a.cartella, a.numero, a.iniziale)))
