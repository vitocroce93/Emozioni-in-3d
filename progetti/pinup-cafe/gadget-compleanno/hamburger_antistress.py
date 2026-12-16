#!/usr/bin/env python3
"""
Emozioni in 3D - Hamburger antistress a fette scorrevoli (gadget compleanni PIN-UP Cafe).

L'hamburger è tagliato in fette parallele inclinate di 45 gradi. Ogni fetta ha sotto un
PERNO A FUNGO che sta dentro una GUIDA nella fetta inferiore: il perno scorre lungo la
guida (la torre si allunga) e ruota su se stesso (la torre si attorciglia). Il fungo non
può uscire dalla guida, quindi le fette restano sempre collegate.
Si stampa in un pezzo unico già montato (print-in-place), in piedi, senza supporti:
tutte le superfici che guardano in giù sono inclinate di 45 gradi.

Colori a strati (un colore per strato, 4 slot AMS): pane, carne, insalata, pomodoro, pane.
Sotto c'è inciso il logo "Emozioni in 3D".
Uso: python3 hamburger_antistress.py
"""
import json, os, sys
import numpy as np
from manifold3d import CrossSection, Manifold, JoinType, set_circular_segments

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, "..", "addobbi-natale"))
from genera_addobbi import (scrivi_3mf, COLORI, cerchio, estrudi, rivoluzione, arrotonda,
                            contorno_ondulato, controlla_appoggio, cambi_colore)  # noqa: E402
set_circular_segments(96)
R = JoinType.Round

# ----------------------------------------------------------------- parametri
DIAM = 62.0                  # diametro del panino
FETTA = 7.0                  # spessore delle fette (misurato perpendicolare al taglio)
GAP = 0.4                    # spazio tra le fette
CORSA_MAX = 13.0             # di quanto può scorrere ogni fetta
GIOCO = 0.35                 # gioco tra fungo e guida
STELO_D, TESTA_D, TESTA_H, COLLO_H = 4.6, 8.4, 2.0, 1.6
ANG = 45.0                   # inclinazione del taglio

# quote (mm) degli strati, dal piatto in su: pane | carne | insalata | pomodoro | pane
Z_PANE1, Z_CARNE, Z_INS, Z_POM, Z_TOP = 12.0, 21.0, 25.0, 28.6, 54.0
LOGO_LARGO = 28.0            # marchio (cuore con la V) inciso sotto
sys.path.insert(0, os.path.join(QUI, "..", "..", "..", "strumenti"))
from marchio import logo_emozioni  # noqa: E402

def forma():
    r = DIAM / 2
    parti = []
    # ogni strato sporge al massimo 0,9 mm oltre quello sotto (si stampa senza supporti)
    pb = [(0, 0), (r - 4.5, 0), (r - 1.0, 3.5), (r, 6.0), (r, Z_PANE1), (0, Z_PANE1)]
    parti.append(("pane", rivoluzione(pb)))
    carne2d = arrotonda(contorno_ondulato(r + 0.35, 0.5, 21), 0.4) ^ cerchio(r + 0.85)
    parti.append(("carne", estrudi(carne2d, Z_CARNE - Z_PANE1, Z_PANE1)))
    ins2d = contorno_ondulato(r + 1.3, 1.3, 13) ^ carne2d.offset(0.7, R)
    parti.append(("insalata", estrudi(ins2d, Z_INS - Z_CARNE, Z_CARNE)))
    pom2d = cerchio(r + 0.2) ^ ins2d.offset(0.85, R)
    parti.append(("pomodoro", estrudi(pom2d, Z_POM - Z_INS, Z_INS)))
    a, b = r, Z_TOP - Z_POM
    prof = [(0, Z_POM), (a - 0.8, Z_POM)] + [(a * np.cos(t), Z_POM + 0.8 + (b - 0.8) * np.sin(t)) for t in np.linspace(0, np.pi / 2, 40)][1:]
    parti.append(("pane", rivoluzione(prof)))
    # firma "Emozioni in 3D" incisa sotto (specchiata: si legge girando l'hamburger)
    logo = logo_emozioni(LOGO_LARGO).mirror([1, 0])
    parti[0] = ("pane", parti[0][1] - estrudi(logo, 0.61, -0.01))
    return parti

# --- sistema "ruotato": i piani di taglio diventano orizzontali (z')
def ruota_giu(m):  return m.rotate([-ANG, 0, 0])
def ruota_su(m):   return m.rotate([ANG, 0, 0])

def stadio(L, w):
    """Asola lungo +y da y=0 a y=L, larga w."""
    return (cerchio(w / 2) + cerchio(w / 2, (0, L))).hull()

def costruisci(esteso=False, torsione=0.0):
    parti = forma()
    tutto = Manifold()
    for _, m in parti: tutto = tutto + m
    T = ruota_giu(tutto)
    b = T.bounding_box(); z0, z1 = b[2], b[5]
    # direzione "verso l'alto" nel sistema ruotato (per allungare la torre verso l'alto)
    su = np.array([0.0, np.sin(np.radians(ANG)), np.cos(np.radians(ANG))])   # (0,0,1) ruotato di -ANG
    dir_y = 1.0 if su[1] >= 0 else -1.0
    # piani di taglio
    tagli = list(np.arange(z0 + FETTA * 1.6, z1 - FETTA * 1.3, FETTA))
    interfacce = []
    for c in tagli:
        # la guida deve stare tutta dentro la fetta: sezione al piano di taglio E sul fondo della camera
        fondo = c - GAP / 2 - COLLO_H - TESTA_H - 2 * GIOCO - 1.2
        sez = T.slice(c) ^ T.slice(fondo)
        dentro = sez.offset(-(TESTA_D / 2 + GIOCO + 2.2), R)
        fascia = dentro ^ CrossSection.square([0.6, 400]).translate([-0.3, -200])
        if fascia.area() < 0.1: continue
        bb = fascia.bounds()
        ya, yb = bb[1], bb[3]
        corsa = min(CORSA_MAX, yb - ya)
        if corsa < 4.0: continue
        y_perno = ya if dir_y > 0 else yb
        interfacce.append((c, y_perno, corsa * dir_y))
    # confini delle fette: tra un'interfaccia e l'altra (le interfacce scartate non tagliano)
    confini = [z0 - 1] + [c for c, _, _ in interfacce] + [z1 + 1]
    big = 300
    lastra = lambda a, b: Manifold.cube([big, big, b - a]).translate([-big / 2, -big / 2, a])
    fette = []
    for i in range(len(confini) - 1):
        a = confini[i] + (GAP / 2 if i > 0 else 0)
        bz = confini[i + 1] - (GAP / 2 if i < len(confini) - 2 else 0)
        fette.append(T ^ lastra(a, bz))
    # perni e guide
    for i, (c, yp, corsa) in enumerate(interfacce):
        sotto, sopra = i, i + 1
        cl = GIOCO
        # guida nella fetta sotto: collo + camera per la testa
        top = c - GAP / 2
        L = abs(corsa); s = 1 if corsa > 0 else -1
        collo = stadio(L, STELO_D + 2 * cl).scale([1, s]).translate([0, yp])
        camera = stadio(L, TESTA_D + 2 * cl).scale([1, s]).translate([0, yp])
        guida = estrudi(collo, COLLO_H + 0.02, top - COLLO_H) + estrudi(camera, TESTA_H + 2 * cl, top - COLLO_H - TESTA_H - 2 * cl)
        fette[sotto] = fette[sotto] - guida
        # fungo attaccato alla fetta sopra
        base = c + GAP / 2
        stelo = Manifold.cylinder(base - (top - COLLO_H - cl) + 0.6, STELO_D / 2, STELO_D / 2, 40).translate([0, yp, top - COLLO_H - cl])
        testa = Manifold.cylinder(TESTA_H, TESTA_D / 2, TESTA_D / 2, 48).translate([0, yp, top - COLLO_H - cl - TESTA_H])
        fette[sopra] = fette[sopra] + stelo + testa
    # stato esteso (solo per i rendering): ogni fetta scorre della corsa e ruota sul perno
    if esteso:
        trasf = []
        off = np.zeros(2); ang_tot = 0.0
        pos = [Manifold() for _ in fette]
        acc = []   # lista di trasformazioni cumulative da applicare
        moved = [fette[0]]
        cum = lambda m: m
        cum_list = [lambda m: m]
        for i, (c, yp, corsa) in enumerate(interfacce):
            prev = cum_list[-1]
            def nuova(m, prev=prev, yp=yp, corsa=corsa, k=i):
                m = m.translate([0, -yp, 0]).rotate([0, 0, torsione * (1 if k % 2 == 0 else -0.6)]).translate([0, yp + corsa, 0])
                return prev(m)
            cum_list.append(nuova)
        fette = [cum_list[i](f) for i, f in enumerate(fette)]
        costruisci.trasformazioni = cum_list
    # ritorno al sistema di stampa
    fette = [ruota_su(f) for f in fette]
    return fette, interfacce, parti

def per_colore(fette):
    """Divide le fette per fasce di quota (colori) nel sistema di stampa."""
    bande = [("pane", -50, Z_PANE1), ("carne", Z_PANE1, Z_CARNE), ("insalata", Z_CARNE, Z_INS),
             ("pomodoro", Z_INS, Z_POM), ("pane", Z_POM, 500)]
    big = 400
    out = []
    for col, a, b in bande:
        lastra = Manifold.cube([big, big, b - a]).translate([-big / 2, -big / 2, a])
        m = Manifold()
        for f in fette: m = m + (f ^ lastra)
        out.append((col, m))
    return out

def salva(m, nome):
    import trimesh
    me = m.to_mesh()
    trimesh.Trimesh(np.asarray(me.vert_properties)[:, :3], np.asarray(me.tri_verts), process=False).export(os.path.join(QUI, "parti", nome))

def main():
    fette, inter, parti = costruisci()
    # controlli
    print("fette:", len(fette), "| interfacce con perno:", len(inter), "| corse:", [round(abs(c), 1) for _, _, c in inter])
    tocchi = sum((fette[i] ^ fette[j]).volume() for i in range(len(fette)) for j in range(i + 1, len(fette)))
    print("compenetrazione tra fette chiuse (deve essere 0):", round(tocchi, 3), "mm3")
    fe, _, _ = costruisci(esteso=True)
    tocchi_e = sum((fe[i] ^ fe[i + 1]).volume() for i in range(len(fe) - 1))
    print("compenetrazione tra fette tutte allungate (deve essere 0):", round(tocchi_e, 3), "mm3")
    # il fungo non esce: se tiro la fetta sopra di 1 mm lungo la normale, tocca la guida
    n = np.array([0, -np.sin(np.radians(ANG)), np.cos(np.radians(ANG))])
    prova = (fette[1].translate(list(n * 1.0)) ^ fette[0]).volume()
    print("fetta 2 tirata via di 1 mm: contatto", round(prova, 2), "mm3 (deve essere > 0: il fungo trattiene)")
    colori = per_colore(fette)
    print("appoggio:", controlla_appoggio("hamburger_antistress", colori) or "ok")
    guide_fuori = sum(((ruota_giu(f)).bounding_box()[2] < ruota_giu(fette[0]).bounding_box()[2] - 0.01) for f in fette)
    print("quota minima di tutto il pezzo:", round(min(f.bounding_box()[2] for f in fette), 3), "mm (deve essere 0)")
    print("fasce colore:", cambi_colore(colori))
    tutto = Manifold()
    for _, m in colori: tutto = tutto + m
    b = tutto.bounding_box()
    print(f"ingombro {b[3]-b[0]:.1f} x {b[4]-b[1]:.1f} x {b[5]-b[2]:.1f} mm, volume pieno {tutto.volume()/1000:.1f} cm3")
    for i, (col, m) in enumerate(colori): salva(m, f"antistress_{i}_{col}.stl")
    for i, f in enumerate(fette): salva(f, f"fetta_{i:02d}.stl")
    # pezzi per il rendering: ogni fetta divisa per colore, chiusa e allungata/attorcigliata
    costruisci(esteso=True, torsione=28.0)
    tr = costruisci.trasformazioni
    import glob
    for f in glob.glob(os.path.join(QUI, "parti", "r_*.stl")): os.remove(f)
    for i, f in enumerate(fette):
        for j, (col, m) in enumerate(per_colore([f])):     # j: i due "pane" (sotto e sopra) restano file distinti
            if m.volume() < 0.01: continue
            salva(m, f"r_chiuso_{i:02d}_{j}_{col}.stl")
            salva(ruota_su(tr[i](ruota_giu(m))), f"r_esteso_{i:02d}_{j}_{col}.stl")
    scrivi_3mf(os.path.join(QUI, "stampa", "hamburger_antistress.3mf"),
               [("hamburger_antistress", [(f"{i}_{c}", c, m) for i, (c, m) in enumerate(colori)], (0, 0))])
    json.dump({
               "n_fette": len(fette)}, open(os.path.join(QUI, "parti", "info.json"), "w"))

if __name__ == "__main__":
    main()
