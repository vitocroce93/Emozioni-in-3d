#!/usr/bin/env python3
"""
Versioni "a incastro" della tortina e del cubetto: ogni pezzo è di UN solo colore.
Si stampa la serie un colore alla volta (niente cambi AMS, niente spreco), poi si montano i pezzi a pressione
(con una goccia di colla se serve).

  torta_pezzi  base rosa (con le sedi), glassa che scende dall'alto, targhetta del nome curva,
               coperchio bianco con perni, 10 ciuffi di panna (si infilano sui perni), candelina "1" con tenone
  cubo_pezzi   scheletro bianco con le sedi sulle facce, 4 disegni da inserire, coperchio con nome e cuoricino da inserire

Uscita:
  stampa/<oggetto>_<colore>.3mf          un file per colore, con tutti i pezzi di quel colore per UNA bomboniera
  parti/<oggetto>_scena.json             i pezzi montati (per le immagini)
  parti/<oggetto>_piatto_scena.json      i pezzi come escono dalla stampante (per le immagini)

Uso: python3 genera_pezzi.py --nome "Martina" [--oggetti torta_pezzi,cubo_pezzi] [--copie 1]
"""
import argparse, json, os
import numpy as np
from manifold3d import Manifold, CrossSection, OpType
from genera import (QUI, FONT, R_, COLORI, testo_2d, cerchio, scatola, prisma_frontale, cuore, stella, logo_sotto,
                    quadrato_tondo, collarino_e_scanalatura, unico, salva_stl, scrivi_3mf, cima_cifra)

INC = 0.12        # gioco per lato degli intarsi (a pressione)
PIENO = 1.2       # quanto entra un intarsio nella sua sede
FUORI = 0.6       # quanto sporge

def a_terra(m):
    b = m.bounding_box()
    return m.translate([-(b[0] + b[3]) / 2, -(b[1] + b[4]) / 2, -b[2]])

def piatto_da_faccia(m):
    """un intarsio messo sulla faccia davanti (-Y) -> sdraiato sul piatto, faccia in alto"""
    return a_terra(m.rotate([-90, 0, 0]))

def bolla(cs, bordo=1.6):
    """sagoma del nome con un bordino tondo attorno (una "etichetta" a forma di scritta)"""
    return cs.offset(bordo, R_)

# ------------------------------------------------------------------ tortina a pezzi
def torta_pezzi(nome, numero="1", iniziale=None):
    R, H, parete, fondo = 30.0, 30.0, 2.8, 1.6
    corpo = Manifold.cylinder(H, R, R, 128)
    vuoto = Manifold.cylinder(H, R - parete, R - parete, 128).translate([0, 0, fondo])
    col, scan = collarino_e_scanalatura(cerchio(R - parete))

    def guscio(r0, r1):
        return Manifold.cylinder(H + 0.02, r1, r1, 128).translate([0, 0, -0.01]) - Manifold.cylinder(H + 2, r0, r0, 128).translate([0, 0, -1])
    davanti = scatola(-60, 60, -60, 0, -1, H + 1)

    def glassa_forma(g, sh):
        """fascia in cima + gocce (allargate di g per la sede), dentro il guscio sh"""
        parti = [sh ^ scatola(-50, 50, -50, 50, H - 3.2 - g, H + 1)]
        lunghe = [11, 7, 13, 8, 12, 6, 10, 13, 7, 11, 9, 12]
        for i, L in enumerate(lunghe):
            ang = i * 30.0 + 15.0
            if abs(((ang - 270.0) + 180.0) % 360.0 - 180.0) < 70.0:
                L = min(L, 9.0)
            w = 3.4 + (i % 3) * 0.6 + g
            goccia = CrossSection.batch_hull([cerchio(w, (0, H - L - g)), CrossSection.square([2 * w + 1.2, 0.1], True).translate([0, H + 0.5])])
            parti.append(((prisma_frontale(goccia) ^ scatola(-60, 60, -60, 0, -1, H + 1)) ^ sh).rotate([0, 0, ang + 90.0]))
        return Manifold.batch_boolean(parti, OpType.Add)

    glassa = glassa_forma(0.0, guscio(R - PIENO, R + FUORI)) ^ scatola(-60, 60, -60, 60, 0, H)
    sede_glassa = glassa_forma(INC, guscio(R - PIENO - INC, R + 2))

    testo = testo_2d(nome, FONT, 36.0, 9.0).translate([0, 10.5])
    eti = bolla(testo)
    nome_p = ((prisma_frontale(eti) ^ guscio(R - PIENO + 0.05, R + 0.3)) + (prisma_frontale(testo) ^ guscio(R + 0.2, R + 0.3 + 0.8))) ^ davanti
    sede_nome = prisma_frontale(eti.offset(INC, R_)) ^ guscio(R - PIENO, R + 2) ^ davanti

    base = corpo - vuoto - sede_glassa - sede_nome + col.translate([0, 0, H]) - logo_sotto(cerchio(R))

    # coperchio bianco: perni per i ciuffi, fessura per la candelina
    T = 6.5
    disco = Manifold.batch_hull([Manifold.cylinder(T - 1.6, R + FUORI, R + FUORI, 128), Manifold.cylinder(T, R - 1.0, R - 1.0, 128)])
    posti = [(np.cos(np.radians(i * 36.0)) * (R - 5.5), np.sin(np.radians(i * 36.0)) * (R - 5.5)) for i in range(10)]
    perni = Manifold.batch_boolean([Manifold.cylinder(2.4, 1.1, 1.0, 24).translate([x, y, T]) for x, y in posti], OpType.Add)
    fessura = scatola(-2.2 - INC, 2.2 + INC, -1.75 - INC, 1.75 + INC, T - 3.2, T + 1)
    coperchio = disco - scan + perni

    # ciuffo di panna con il foro per il perno (stampato in piedi, foro sotto)
    ciuffo = Manifold.batch_hull([Manifold.cylinder(0.1, 4.0, 4.0, 48),
                                  Manifold.sphere(1.0, 48).scale([3.6, 3.6, 2.6]).translate([0, 0, 2.6]),
                                  Manifold.sphere(0.6, 16).translate([0, 0, 6.2])])
    ciuffo = ciuffo - Manifold.cylinder(2.7, 1.25, 1.25, 24).translate([0, 0, -0.01])

    # candelina: "1" + stoppino + fiamma, piatta, con un tenone sotto
    uno = testo_2d(numero, FONT, 30.0, 17.0)
    b = uno.bounds(); uno = uno.translate([0, -b[1]]); h1 = b[3] - b[1]
    xs = cima_cifra(uno, h1)                               # stoppino sul punto più alto della cifra
    fiamma = CrossSection.batch_hull([cerchio(2.6, (xs, h1 + 3.4)), cerchio(0.5, (xs, h1 + 9.0))])
    stoppino = CrossSection.square([1.4, 2.4], True).translate([xs, h1 + 0.6])
    xt = cima_cifra(uno, h1, in_basso=True)
    tenone = CrossSection.square([4.4, 3.4], True).translate([xt, -1.5])
    piatta = CrossSection.batch_boolean([uno, fiamma, stoppino, tenone], OpType.Add)
    cand_m = Manifold.extrude(piatta, 3.5).rotate([90, 0, 0]).translate([-xt, 1.75, T])   # montata: tenone nella fessura
    coperchio = coperchio - fessura

    pezzi = [
        {"nome": "base", "colore": "rosa", "montato": [unico(base)]},
        {"nome": "glassa", "colore": "bianco", "montato": [glassa], "stampa": a_terra(glassa.rotate([180, 0, 0]))},
        {"nome": "nome", "colore": "bianco", "montato": [nome_p]},
        {"nome": "coperchio", "colore": "bianco", "montato": [coperchio.translate([0, 0, H])]},
        {"nome": "panna", "colore": "rosa", "montato": [ciuffo.translate([x, y, H + T]) for x, y in posti], "stampa": a_terra(ciuffo)},
        {"nome": "candelina", "colore": "lilla", "montato": [cand_m.translate([0, 0, H])], "stampa": a_terra(Manifold.extrude(piatta, 3.5))},
    ]
    return pezzi

# ------------------------------------------------------------------ cubetto a pezzi
def cubo_pezzi(nome, numero="1", iniziale=None):
    S, Hb, Tl, parete, fondo, rs = 46.0, 39.0, 7.0, 2.6, 1.6, 4.0
    sez = quadrato_tondo(S, rs); sez_in = sez.offset(-parete, R_)
    corpo = Manifold.extrude(sez, Hb) - Manifold.extrude(sez_in, Hb).translate([0, 0, fondo])
    col, scan = collarino_e_scanalatura(sez_in)
    PW, PH, inc = 34.0, 29.0, 0.4
    zc = Hb / 2 + 0.5
    pannello = scatola(-PW / 2, PW / 2, -S / 2 - 1, -S / 2 + inc, zc - PH / 2, zc + PH / 2)
    fondo_sede = -S / 2 + inc + PIENO                       # y del fondo della sede
    ini = nome.strip()[:1].upper() if iniziale is None else iniziale
    disegni = [("iniziale", "rosa", testo_2d(ini, FONT, 26.0, 21.0)),
               ("stella", "lilla", stella(13.0)),
               ("cuore", "rosa", cuore(23.0)),
               ("numero", "giallo", testo_2d(numero, FONT, 26.0, 22.0))]
    pezzi, base = [], corpo
    for k, (n, c, cs) in enumerate(disegni):
        rot = -90.0 * k
        spess = PIENO + inc + FUORI
        intarsio = Manifold.extrude(cs.translate([0, zc]), spess).rotate([90, 0, 0]).translate([0, fondo_sede, 0])
        sede = Manifold.extrude(cs.offset(INC, R_).translate([0, zc]), 10).rotate([90, 0, 0]).translate([0, fondo_sede, 0])
        base = base - pannello.rotate([0, 0, rot]) - sede.rotate([0, 0, rot])
        pezzi.append({"nome": n, "colore": c, "montato": [intarsio.rotate([0, 0, rot])], "stampa": piatto_da_faccia(intarsio)})
    base = base + col.translate([0, 0, Hb]) - logo_sotto(sez)

    coperchio = Manifold.batch_hull([Manifold.extrude(sez, Tl - 1.2), Manifold.extrude(sez.offset(-1.2, R_), Tl)]) - scan
    testo = testo_2d(nome, FONT, 36.0, 10.0).translate([0, 2.0])
    eti = bolla(testo)
    cuor = cuore(7.0).translate([0, -13.0])
    etichetta = (Manifold.extrude(eti, PIENO + 0.4) + Manifold.extrude(testo, 0.8).translate([0, 0, PIENO + 0.4])).translate([0, 0, Tl - PIENO])
    cuoricino = Manifold.extrude(cuor, PIENO + FUORI).translate([0, 0, Tl - PIENO])
    coperchio = coperchio - Manifold.extrude(eti.offset(INC, R_), 5).translate([0, 0, Tl - PIENO]) \
        - Manifold.extrude(cuor.offset(INC, R_), 5).translate([0, 0, Tl - PIENO])
    return [{"nome": "scheletro", "colore": "bianco", "montato": [unico(base)]},
            {"nome": "coperchio", "colore": "bianco", "montato": [coperchio.translate([0, 0, Hb])],
             "stampa": a_terra(coperchio)}] + pezzi + [
            {"nome": "nome", "colore": "rosa", "montato": [etichetta.translate([0, 0, Hb])], "stampa": a_terra(etichetta)},
            {"nome": "cuoricino", "colore": "lilla", "montato": [cuoricino.translate([0, 0, Hb])], "stampa": a_terra(cuoricino)}]

# ------------------------------------------------------------------ uscita
OGGETTI = {"torta_pezzi": torta_pezzi, "cubo_pezzi": cubo_pezzi}

def disponi(pezzi, lato=240.0, gap=6.0):
    """scaffali sul piatto: restituisce [(pezzo, x, y)]"""
    x = y = riga = 0.0; out = []
    for p in sorted(pezzi, key=lambda p: -(p.bounding_box()[4] - p.bounding_box()[1])):
        b = p.bounding_box(); w, d = b[3] - b[0], b[4] - b[1]
        if x + w > lato:
            x, y, riga = 0.0, y + riga + gap, 0.0
        out.append((p.translate([x - b[0], y - b[1], 0]), x, y))
        x += w + gap; riga = max(riga, d)
    return out

def genera(ogg, nome, copie, cartella, numero="1", iniziale=None):
    pezzi = OGGETTI[ogg](nome, numero, iniziale)
    os.makedirs(os.path.join(cartella, "parti"), exist_ok=True); os.makedirs(os.path.join(cartella, "stampa"), exist_ok=True)
    rapporto, scena, piatto = {}, [], []
    # controlli: i pezzi montati non si compenetrano, ogni pezzo da stampare è uno solo e poggia sul piatto
    tutti = [(p["nome"], m) for p in pezzi for m in p["montato"]]
    for i in range(len(tutti)):
        for j in range(i + 1, len(tutti)):
            v = (tutti[i][1] ^ tutti[j][1]).volume()
            assert v < 0.05, f"{ogg}: {tutti[i][0]} e {tutti[j][0]} si compenetrano ({v:.2f} mm³)"
    per_colore = {}
    for p in pezzi:
        st = p.get("stampa") or a_terra(p["montato"][0])
        n = len([q for q in st.decompose() if q.volume() > 0.3])
        assert n == 1, f"{ogg}/{p['nome']}: {n} pezzi staccati"
        b = st.bounding_box()
        rapporto[p["nome"]] = {"colore": p["colore"], "quanti": len(p["montato"]) * copie,
                               "misure_mm": [round(b[3] - b[0], 1), round(b[4] - b[1], 1), round(b[5] - b[2], 1)],
                               "volume_cm3": round(st.volume() / 1000, 2)}
        per_colore.setdefault(p["colore"], []).extend([(p["nome"], st)] * (len(p["montato"]) * copie))
        for k, m in enumerate(p["montato"]):
            f = os.path.join(cartella, "parti", f"{ogg}_{p['nome']}_{k}.stl")
            salva_stl(m, f); scena.append({"stl": f, "colore": COLORI[p["colore"]]})
    # un 3MF per colore; e il "piatto" di tutti i pezzi di una bomboniera, per l'immagine
    ox = 0.0
    for colore, lista in per_colore.items():
        disposti = disponi([m for _, m in lista])
        nomi = [n for n, _ in sorted(lista, key=lambda t: -(t[1].bounding_box()[4] - t[1].bounding_box()[1]))]
        scrivi_3mf(os.path.join(cartella, "stampa", f"{ogg}_{colore}.3mf"),
                   [(f"{ogg}_{n}_{i}", [("pezzo", colore, m.translate([-x, -y, 0]))], (x, y)) for i, (n, (m, x, y)) in enumerate(zip(nomi, disposti))])
        if copie == 1:
            gruppo = Manifold.batch_boolean([m for m, _, _ in disponi([m for _, m in lista], lato=110.0, gap=5.0)], OpType.Add)
            b = gruppo.bounding_box()
            f = os.path.join(cartella, "parti", f"{ogg}_piatto_{colore}.stl")
            salva_stl(gruppo.translate([ox - b[0], -b[1], 0]), f); piatto.append({"stl": f, "colore": COLORI[colore]})
            ox += (b[3] - b[0]) + 14.0
    json.dump(scena, open(os.path.join(cartella, "parti", f"{ogg}_scena.json"), "w"), indent=1)
    if piatto:
        json.dump(piatto, open(os.path.join(cartella, "parti", f"{ogg}_piatto_scena.json"), "w"), indent=1)
    return rapporto

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--nome", default="Martina")
    ap.add_argument("--oggetti", default=",".join(OGGETTI))
    ap.add_argument("--copie", type=int, default=1)
    ap.add_argument("--numero", default="1", help="l'età: 1, 2, 3...")
    ap.add_argument("--iniziale", default=None)
    ap.add_argument("--cartella", default=QUI)
    a = ap.parse_args()
    for o in a.oggetti.split(","):
        print(o)
        for k, v in genera(o, a.nome, a.copie, a.cartella, a.numero, a.iniziale).items():
            print("  ", k, v)
