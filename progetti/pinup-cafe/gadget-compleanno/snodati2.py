#!/usr/bin/env python3
"""
Emozioni in 3D - altri snodati (stesso snodo del pesciolino, vedi snodati.py):
  serpente  - testa + corpo a segmenti + coda (un colore + occhi), logo Emozioni in 3D sotto la testa
  drago     - testa con corna, ali, corpo e coda a segmenti, cresta (un colore + occhi), logo sotto
  hotdog    - linea PIN-UP: panino, wurstel snodato e senape a zig-zag; logo PIN-UP inciso sotto
Colori a strati (un colore per strato). Uso: python3 snodati2.py [pose]
"""
import os, sys, json
import numpy as np
from manifold3d import CrossSection, Manifold, JoinType
QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import snodati as S                                  # noqa: E402
from snodati import catena, controlla, dettagli, posa, salva, ruota_figlio  # noqa: E402
from genera_addobbi import (scrivi_3mf, COLORI, cerchio, ellisse, poligono, arrotonda, arco, tratto,
                            estrudi, controlla_appoggio, cambi_colore, logo_2d)  # noqa: E402
R = JoinType.Round

def catena_lineare(sil, tagli, rho_max=5.2, rloc=45.0):
    """Taglia la sagoma con linee verticali e mette uno snodo su ogni taglio (asse y=0)."""
    lim = [-400] + list(tagli) + [400]
    pezzi = [sil ^ CrossSection.square([b - a, 400]).translate([a, -200]) for a, b in zip(lim[:-1], lim[1:])]
    snodi = []
    for i, x in enumerate(tagli):
        fascia = sil ^ CrossSection.square([0.4, 400]).translate([x - 0.2, -200])
        bb = fascia.bounds(); semi = min(-bb[1], bb[3])
        rho = min(rho_max, semi - 0.9); r = round(0.45 * rho, 2); w = round(0.85 * r, 2)
        snodi.append({"padre": i, "figlio": i + 1, "c": (float(x), 0.0), "dir": 0.0, "rho": rho, "r": r, "w": w, "rloc": rloc})
    return pezzi, snodi

def profilo(xs, semi):
    xs = np.asarray(xs); semi = np.asarray(semi)
    return poligono(np.vstack([np.column_stack([xs, semi]), np.column_stack([xs[::-1], -semi[::-1]])]))

# ----------------------------------------------------------------- SERPENTE
def serpente():
    testa = ellisse(15, 11.5, (-84, 0))
    xs = np.linspace(-78, 96, 120)
    semi = 7.6 - 2.6 * np.clip((xs + 10) / 106, 0, 1) ** 1.3           # si assottiglia verso la coda
    corpo = profilo(xs, semi) + cerchio(semi[-1], (xs[-1], 0))
    lingua = tratto([(-98, 0), (-104, 0)], [0.9, 0.9]) + tratto([(-104, 0), (-107, 2.2)], [0.8, 0.7]) + tratto([(-104, 0), (-107, -2.2)], [0.8, 0.7])
    sil = arrotonda(testa + corpo + lingua, 0.8)
    tagli = list(np.arange(-68, 84, 11.6))
    pezzi, snodi = catena_lineare(sil, tagli, rho_max=5.0)
    seg, seg2d = catena(pezzi, snodi)
    occhi = cerchio(3.6, (-88, 5.2)) + cerchio(3.6, (-88, -5.2))
    pup = (cerchio(1.8, (-89, 5.4)) + cerchio(1.8, (-89, -5.0)))
    narici = cerchio(0.7, (-97, 1.6)) + cerchio(0.7, (-97, -1.6))
    b, n, logo = dettagli(occhi, pup + narici, (-82, 0), 20, seg2d[0])
    seg[0] = seg[0] - estrudi(logo, 0.61, -0.01)
    return seg, snodi, b, n

# ----------------------------------------------------------------- DRAGO
def drago():
    testa = ellisse(15, 11, (-62, 0)) + ellisse(9, 7.5, (-74, 0))            # testa + muso
    corna = (poligono([(-60, 7), (-44, 22), (-52, 5)]).offset(1.3, R) + poligono([(-60, -7), (-44, -22), (-52, -5)]).offset(1.3, R))
    collo_petto = ellisse(18, 12, (-38, 0))
    ala = poligono([(-44, 10), (-36, 30), (-28, 40), (-8, 34), (-14, 10)])
    for cx, cy, rr in ((-24, 30, 5.0), (-14, 27, 4.6), (-38, 24, 3.6)):      # smerli da pipistrello
        ala = ala - cerchio(rr, (cx, cy + rr * 0.9))
    ali = arrotonda(ala.offset(1.0, R), 0.8) + arrotonda(ala.mirror([0, 1]).offset(1.0, R), 0.8)
    xs = np.linspace(-26, 88, 100)
    semi = 10 - 5.0 * np.clip((xs + 26) / 114, 0, 1) ** 1.1
    corpo = profilo(xs, semi)
    punta = poligono([(84, 0), (92, 9), (104, 0), (92, -9)]).offset(1.0, R)
    zampe = CrossSection()
    for x in (-30, 6):
        zampe = zampe + tratto([(x, 9), (x - 3, 16)], [3.0, 2.4]) + tratto([(x, -9), (x - 3, -16)], [3.0, 2.4])
    sil = arrotonda(testa + corna + collo_petto + ali + corpo + punta + zampe, 0.8)
    tagli = [-16, -4, 8, 20, 31.5, 43, 54, 65, 76]
    pezzi, snodi = catena_lineare(sil, tagli, rho_max=5.4)
    seg, seg2d = catena(pezzi, snodi)
    occhi = cerchio(4.0, (-64, 5.5)) + cerchio(4.0, (-64, -5.5))
    pup = cerchio(2.0, (-65.5, 5.7)) + cerchio(2.0, (-65.5, -5.3))
    narici = cerchio(0.8, (-79, 2.2)) + cerchio(0.8, (-79, -2.2))
    venature = CrossSection()
    for sy in (1, -1):
        for (a, b2) in (((-38, 13), (-30, 32)), ((-30, 13), (-21, 30)), ((-22, 12), (-11, 28))):
            venature = venature + tratto([(a[0], sy * a[1]), (b2[0], sy * b2[1])], [0.6, 0.6])
    b, n, logo = dettagli(occhi + venature, pup + narici, (-40, 0), 22, seg2d[0])
    seg[0] = seg[0] - estrudi(logo, 0.61, -0.01)
    return seg, snodi, b, n

# ----------------------------------------------------------------- HOT DOG (linea PIN-UP)
H_PANE, H_WURST, H_SENAPE = 5.0, 3.0, 0.8

def hotdog():
    """Strati: pane 0-5, wurstel 5-8, senape 8-8,8. Il wurstel sporge dalle punte del panino."""
    L = 96.0
    pane = arrotonda(CrossSection.square([L, 30], center=True), 13.0)
    wurst = arrotonda(CrossSection.square([L + 14, 15], center=True), 7.4)
    sil = arrotonda(pane + wurst, 0.5)                       # base: il pane regge anche le punte del wurstel
    tagli = list(np.arange(-38, 40, 12.6))
    pezzi, snodi = catena_lineare(sil, tagli, rho_max=5.2, rloc=19.0)
    S_H, S_A = S.H, S.ANGOLO
    S.H, S.ANGOLO = H_PANE, 15.0                              # snodi nello spessore del pane, piega +/-15 gradi
    seg, seg2d = catena(pezzi, snodi)
    S.H = S_H
    # wurstel e senape seguono i segmenti (stessi tagli): niente pezzi che attraversano uno snodo
    # le teste degli snodi si fermano 1 mm sotto il wurstel: il wurstel del "padre" le copre come un tetto
    for t in snodi:
        c = t["c"]; f = t["figlio"]
        taglio = Manifold.cylinder(H_PANE, t["rho"] + S.G + 0.05, t["rho"] + S.G + 0.05, 64).translate([c[0], c[1], H_PANE - 1.0])
        seg[f] = seg[f] - taglio
    wurst_seg, senape_seg = [], []
    zig = CrossSection()
    xs = np.arange(-L / 2 - 2, L / 2 + 2, 7.0)
    for i, x in enumerate(xs[:-1]):
        y0, y1 = (4.0, -4.0) if i % 2 == 0 else (-4.0, 4.0)
        zig = zig + tratto([(x, y0), (x + 7, y1)], [1.1, 1.1])
    for i, p2 in enumerate(seg2d):
        corpo = p2.offset(-0.6, R)
        for t in snodi:
            if t["padre"] == i: corpo = corpo + (cerchio(t["rho"] - 0.3, t["c"]))          # tetto sopra lo snodo
            if t["figlio"] == i: corpo = corpo - cerchio(t["rho"] + S.G + 0.3, t["c"])     # il figlio non entra sotto il tetto
        w = wurst ^ corpo
        wurst_seg.append(estrudi(w, H_WURST, H_PANE - 0.01))
        senape_seg.append(estrudi(zig ^ w.offset(-1.0, R), H_SENAPE, H_PANE + H_WURST - 0.02))
    corpi = [m + wurst_seg[i] + senape_seg[i] for i, m in enumerate(seg)]
    # logo PIN-UP inciso sotto il primo segmento lungo? Il logo va su più segmenti: lo divido
    logo = logo_2d(40).mirror([1, 0])
    for i, p2 in enumerate(seg2d):
        pezzo = logo ^ p2.offset(-1.0, R)
        if pezzo.area() > 0.01:                       # estrudere una forma vuota darebbe un solido non valido
            seg[i] = seg[i] - estrudi(pezzo, 0.61, -0.01)
    return seg, snodi, wurst_seg, senape_seg

def main(pose=False):
    COLORI.update({"verde": "#3FA34D", "viola": "#7B3FC4", "bianco": "#F4F4F0", "nero": "#202020",
                   "pane": "#D9A04E", "wurstel": "#B4472E", "senape": "#F2C230"})
    import glob
    for nome, fn, col in (("serpente", serpente, "verde"), ("drago", drago, "viola")):
        seg, sn, b, n = fn()
        ok = controlla(seg, sn, nome)
        corpo = Manifold()
        for s in seg: corpo = corpo + s
        parti = [(col, corpo), ("bianco", b), ("nero", n)]
        print("   appoggio:", controlla_appoggio(nome, parti) or "ok", "| fasce:", cambi_colore(parti))
        bb = corpo.bounding_box(); print(f"   ingombro {bb[3]-bb[0]:.0f} x {bb[4]-bb[1]:.0f} x 9.8 mm, volume {corpo.volume()/1000:.1f} cm3")
        scrivi_3mf(os.path.join(QUI, "stampa", f"{nome}_snodato.3mf"), [(nome, [(c, c, m) for c, m in parti], (0, 0))])
        if pose:
            for f in glob.glob(os.path.join(QUI, "parti", f"posa_{nome}_*.stl")): os.remove(f)
            for pn, fa in (("dritto", lambda k, s: 0.0), ("piegato", lambda k, s: 22.0 * np.sin(k * 0.9))):
                for i, m in enumerate(posa(seg, sn, fa)): salva(m, f"posa_{nome}_{pn}_{i:02d}_{col}.stl")
                salva(b, f"posa_{nome}_{pn}_90_bianco.stl"); salva(n, f"posa_{nome}_{pn}_91_nero.stl")
    seg, sn, ws, ss = hotdog()
    # controllo degli snodi con wurstel e senape attaccati ai loro segmenti
    pezzi = [seg[i] + ws[i] + ss[i] for i in range(len(seg))]
    controlla(pezzi, sn, "hotdog (piega +/-15)")
    S.ANGOLO = 28.0
    pane = Manifold(); wu = Manifold(); se = Manifold()
    for i in range(len(seg)): pane = pane + seg[i]; wu = wu + ws[i]; se = se + ss[i]
    parti = [("pane", pane), ("wurstel", wu), ("senape", se)]
    print("   appoggio:", controlla_appoggio("hotdog", parti) or "ok", "| fasce:", cambi_colore(parti))
    bb = (pane + wu).bounding_box(); print(f"   ingombro {bb[3]-bb[0]:.0f} x {bb[4]-bb[1]:.0f} x {H_PANE + H_WURST + H_SENAPE:.1f} mm")
    scrivi_3mf(os.path.join(QUI, "stampa", "hotdog_snodato.3mf"), [("hotdog", [(c, c, m) for c, m in parti], (0, 0))])
    if pose:
        for f in glob.glob(os.path.join(QUI, "parti", "posa_hotdog_*.stl")): os.remove(f)
        for pn, fa in (("dritto", lambda k, s: 0.0), ("piegato", lambda k, s: 12.0 * np.sin(k * 1.1 + 0.6))):
            for nm, lst in (("pane", seg), ("wurstel", ws), ("senape", ss)):
                for i, m in enumerate(posa(lst, sn, fa)): salva(m, f"posa_hotdog_{pn}_{nm}{i:02d}_{nm}.stl")

if __name__ == "__main__":
    main(pose=len(sys.argv) > 1 and sys.argv[1] == "pose")
