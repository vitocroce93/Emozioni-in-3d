#!/usr/bin/env python3
"""
Emozioni in 3D - Pesciolino e polpo SNODATI (flexi), stampati in un pezzo unico già articolato.

Snodo: il segmento "figlio" ha una TESTA TONDA (bombata in altezza) su un collo; il
segmento "padre" ha la SEDE tonda con una feritoia a ventaglio per il collo. Il figlio
ruota attorno al centro della testa di +/- ANGOLO gradi; la testa è più larga della
feritoia (non esce di lato) e bombata (non si sfila in verticale). Il bordo tra i due
segmenti è un arco centrato sullo snodo, quindi ruotando il gioco resta costante.
Tutte le superfici che guardano in giù sono inclinate meno di 45 gradi: niente supporti.

Colori a strati (un colore per strato): base del corpo, poi bianco (occhi, dettagli),
poi nero (pupille, bocca). Sotto: logo "Emozioni in 3D" inciso.
Uso: python3 snodati.py
"""
import json, os, sys
import numpy as np
from manifold3d import CrossSection, Manifold, JoinType, FillRule, set_circular_segments

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, "..", "addobbi-natale"))
sys.path.insert(0, os.path.join(QUI, "..", "..", "..", "strumenti"))
from genera_addobbi import (scrivi_3mf, COLORI, cerchio, ellisse, poligono, arrotonda, arco, tratto,
                            estrudi, controlla_appoggio, cambi_colore)  # noqa: E402
from marchio import logo_emozioni  # noqa: E402
set_circular_segments(72)
R = JoinType.Round

H = 8.0              # spessore del corpo
G = 0.35             # gioco
ANGOLO = 28.0        # rotazione max di ogni snodo
BOMBA = 1.2          # di quanto la testa dello snodo è più larga a metà altezza
H_BIANCO, H_NERO = 1.0, 0.8

def testa_bombata(c, r, gioco=0.0):
    """Cilindro bombato (raggio r agli estremi, r+BOMBA a metà altezza), opzionalmente allargato."""
    rr = r + gioco
    prof = [(0, -gioco), (rr, -gioco), (rr + BOMBA, H / 2), (rr, H + gioco), (0, H + gioco)]
    return Manifold.revolve(CrossSection([np.array(prof)]), 0, 360).translate([c[0], c[1], 0])

def ventaglio(c, r_in, r_out, dir_ang, mezzo, w):
    """Regione spazzata dal collo (largo w) ruotando di +/- mezzo gradi attorno a c."""
    out = CrossSection()
    for a in np.linspace(-mezzo, mezzo, 17):
        t = np.radians(dir_ang + a); u = np.array([np.cos(t), np.sin(t)]); n = np.array([-u[1], u[0]])
        p = np.array(c)
        pts = [p + u * r_in + n * w / 2, p + u * r_out + n * w / 2, p + u * r_out - n * w / 2, p + u * r_in - n * w / 2]
        out = out + CrossSection([np.array(pts)], FillRule.EvenOdd)
    return out

def spicchio(c, raggio, dir_ang, mezzo):
    a = np.radians(np.linspace(dir_ang - mezzo, dir_ang + mezzo, 48))
    return CrossSection([np.array([c] + [(c[0] + raggio * np.cos(t), c[1] + raggio * np.sin(t)) for t in a])], FillRule.EvenOdd)

def catena(pezzi, snodi):
    """pezzi: forme 2D grezze già divise da tagli dritti; snodi: dict {padre, figlio, c, dir, rho, r, w}.
    Per ogni snodo: il padre finisce con un tondo (raggio rho) centrato sullo snodo e ha due tacche
    a V ai lati (spazio per la rotazione); il figlio ha l'incavo rho+G, il collo e la testa."""
    seg = list(pezzi)
    sil = CrossSection()
    for p in pezzi: sil = sil + p
    for s in snodi:
        p, f, c, d, rho, r, w = s["padre"], s["figlio"], tuple(s["c"]), s["dir"], s["rho"], s["r"], s["w"]
        rloc = s.get("rloc", 2 * rho + 6)
        seg[p] = seg[p] + (cerchio(rho, c) ^ sil)
        vietato = (cerchio(rloc, c) - cerchio(rho, c)) ^ spicchio(c, rloc, d, 90 + ANGOLO + 4)
        seg[p] = seg[p] - vietato
        seg[f] = seg[f] - cerchio(rho + G, c)
        seg[f] = seg[f] + ventaglio(c, 0, rho + G + 1.6, d, 0, w)
        seg[p] = seg[p] - ventaglio(c, r * 0.5, rho + 0.2, d, ANGOLO + 2, w + 2 * G)
    # le tacche di uno snodo possono aver mangiato il tondo di uno snodo vicino: lo rimetto
    for s in snodi:
        p, c, d, rho, r, w = s["padre"], tuple(s["c"]), s["dir"], s["rho"], s["r"], s["w"]
        anello = (cerchio(rho, c) ^ sil) - ventaglio(c, r * 0.5, rho + 0.2, d, ANGOLO + 2, w + 2 * G)
        for t in snodi:                       # senza invadere l'incavo di altri figli
            if t is not s: anello = anello - cerchio(t["rho"] + G, tuple(t["c"]))
        seg[p] = seg[p] + anello
    seg3d = [estrudi(x, H) for x in seg]
    for s in snodi:
        seg3d[s["padre"]] = seg3d[s["padre"]] - testa_bombata(s["c"], s["r"], G)
        seg3d[s["figlio"]] = seg3d[s["figlio"]] + testa_bombata(s["c"], s["r"])
    return seg3d, seg

def ruota_figlio(m, c, ang):
    return m.translate([-c[0], -c[1], 0]).rotate([0, 0, ang]).translate([c[0], c[1], 0])

def controlla(seg3d, snodi, nome):
    tot = sum((seg3d[i] ^ seg3d[j]).volume() for i in range(len(seg3d)) for j in range(i + 1, len(seg3d)))
    piegati = 0.0
    for s in snodi:
        for a in (-ANGOLO * 0.95, ANGOLO * 0.95):
            piegati += (seg3d[s["padre"]] ^ ruota_figlio(seg3d[s["figlio"]], s["c"], a)).volume()
    tr = []
    for k, s in enumerate(snodi):
        t = np.radians(s["dir"]); u = np.array([np.cos(t), np.sin(t)])
        a = (seg3d[s["padre"]] ^ seg3d[s["figlio"]].translate([u[0] * 1.2, u[1] * 1.2, 0])).volume()
        b = (seg3d[s["padre"]] ^ seg3d[s["figlio"]].translate([0, 0, 1.4])).volume()
        p = sum((seg3d[s["padre"]] ^ ruota_figlio(seg3d[s["figlio"]], s["c"], x)).volume() for x in (-ANGOLO * 0.95, ANGOLO * 0.95))
        if a < 0.01 or b < 0.01 or p > 0.05:
            print(f"   snodo {k}: rho {s['rho']:.1f} r {s['r']:.1f} | tiro in fuori {a:.2f} | tiro su {b:.2f} | piegato {p:.1f}")
        tr += [a, b]
    print(f"{nome}: segmenti {len(seg3d)}, snodi {len(snodi)} | compenetrazione da dritto {tot:.3f} mm3, "
          f"piegato a +/-{ANGOLO*0.95:.0f} gradi {piegati:.3f} mm3 (devono essere 0) | "
          f"tirando un segmento (1,2 mm in fuori / 1,4 mm in su) contatto minimo {min(tr):.2f} mm3 (deve essere > 0)")
    return tot < 0.05 and piegati < 0.05 and min(tr) > 0.01

def dettagli(bianchi, neri, logo_c, logo_w, zona):
    """Rilievi (bianco, e nero sopra il bianco) solo dentro 'zona'; logo inciso sotto."""
    zona_in = zona.offset(-1.2, R)
    b = estrudi((bianchi + neri.offset(0.4, R)) ^ zona_in, H_BIANCO, H - 0.01)
    n = estrudi(neri ^ zona_in, H_NERO, H + H_BIANCO - 0.02)
    logo = logo_emozioni(logo_w).mirror([1, 0]).translate(logo_c) ^ zona.offset(-1.5, R)
    return b, n, logo

# ----------------------------------------------------------------- PESCIOLINO
def pesciolino():
    L = 112.0
    xs = np.linspace(-L / 2 + 4, L / 2 - 12, 200)
    alt = 17.5 * np.sqrt(np.clip(1 - ((xs + 8) / 50) ** 2, 0, 1))
    alt = np.maximum(alt, 6.2)
    corpo = arrotonda(poligono(np.vstack([np.column_stack([xs, alt]), np.column_stack([xs[::-1], -alt[::-1]])])), 2.0)
    coda = arrotonda(poligono([(L / 2 - 18, 0), (L / 2 + 4, 17), (L / 2 - 2, 0), (L / 2 + 4, -17)]).offset(1.6, R), 1.2)
    pinna = arrotonda(poligono([(-26, 14), (-12, 24), (-2, 14)]).offset(1.0, R), 0.8)
    sil = arrotonda(corpo + coda + pinna, 0.6)
    tagli = [-12, 0, 11, 21, 31]
    lim = [-300] + tagli + [300]
    pezzi = [sil ^ CrossSection.square([b - a, 300]).translate([a, -150]) for a, b in zip(lim[:-1], lim[1:])]
    snodi = []
    for i, x in enumerate(tagli):
        fascia = sil ^ CrossSection.square([0.4, 300]).translate([x - 0.2, -150])
        bb = fascia.bounds(); semi = min(-bb[1], bb[3])
        rho = min(5.2, semi - 0.9); r = round(0.45 * rho, 2); w = round(0.85 * r, 2)
        snodi.append({"padre": i, "figlio": i + 1, "c": (float(x), 0.0), "dir": 0.0, "rho": rho, "r": r, "w": w, "rloc": 45.0})
    seg, seg2d = catena(pezzi, snodi)
    occhio = cerchio(5.2, (-38, 4.5)); pup = cerchio(2.6, (-39, 5.0)) - cerchio(0.9, (-40, 6.0))
    bocca = arco((-50, -2.0), 3.0, 200, 320, 1.2)
    b, n, logo = dettagli(occhio, pup + bocca, (-27, -1.5), 26, seg2d[0])
    seg[0] = seg[0] - estrudi(logo, 0.61, -0.01)
    return seg, snodi, b, n

# ----------------------------------------------------------------- POLPO (8 tentacoli a stella)
def polpo():
    RT = 17.0                                   # raggio della testa
    testa = cerchio(RT)
    pezzi = [testa]; snodi = []
    raggi = [RT, RT + 11.5, RT + 21.5]          # snodi lungo ogni tentacolo
    fine = RT + 31.0
    larg = [6.0, 5.0, 4.0, 3.2]                 # mezza larghezza del tentacolo
    for k in range(8):
        ang = 22.5 + 45 * k
        u = np.array([np.cos(np.radians(ang)), np.sin(np.radians(ang))])
        prev = 0
        punti = [u * rr for rr in raggi] + [u * fine]
        for j in range(3):
            a, b2 = punti[j], punti[j + 1]
            raw = (cerchio(larg[j], tuple(a)) + cerchio(larg[j + 1], tuple(b2))).hull()
            if j == 2:   # punta arrotolata
                raw = raw + cerchio(larg[3] + 0.8, tuple(b2))
            # taglio dritto all'inizio del segmento (il resto lo sistema catena())
            raw = raw ^ CrossSection.square([200, 200]).translate([0, -100]).rotate(ang).translate(list(a))
            if j < 2:
                raw = raw ^ CrossSection.square([200, 200]).translate([-200, -100]).rotate(ang).translate(list(b2))
            idx = len(pezzi); pezzi.append(raw)
            rho = larg[j] - 0.8 if j else 5.0
            r = round(0.45 * rho, 2); w = round(0.85 * r, 2)
            snodi.append({"padre": prev, "figlio": idx, "c": (float(a[0]), float(a[1])), "dir": ang, "rho": rho, "r": r, "w": w})
            prev = idx
    seg, seg2d = catena(pezzi, snodi)
    occhi = cerchio(4.6, (-6.5, 3.0)) + cerchio(4.6, (6.5, 3.0))
    pup = (cerchio(2.3, (-6.0, 2.6)) + cerchio(2.3, (7.0, 2.6))) - (cerchio(0.8, (-5.3, 3.6)) + cerchio(0.8, (7.7, 3.6)))
    bocca = arco((0.4, -4.0), 3.6, 200, 340, 1.3)
    b, n, logo = dettagli(occhi, pup + bocca, (0, 0), 24, seg2d[0])
    seg[0] = seg[0] - estrudi(logo, 0.61, -0.01)
    return seg, snodi, b, n

def salva(m, nome):
    import trimesh
    me = m.to_mesh()
    trimesh.Trimesh(np.asarray(me.vert_properties)[:, :3], np.asarray(me.tri_verts), process=False).export(os.path.join(QUI, "parti", nome))

def main():
    COLORI.update({"arancio": "#E8742A", "azzurro": "#2E8FD0", "bianco": "#F4F4F0", "nero": "#202020"})
    import glob
    for nome, fn, col in (("pesciolino_snodato", pesciolino, "azzurro"), ("polpo_snodato", polpo, "arancio")):
        seg, snodi, b, n = fn()
        ok = controlla(seg, snodi, nome)
        corpo = Manifold()
        for s in seg: corpo = corpo + s
        parti = [(col, corpo), ("bianco", b), ("nero", n)]
        print("   appoggio:", controlla_appoggio(nome, parti) or "ok", "| fasce:", cambi_colore(parti))
        bb = corpo.bounding_box(); print(f"   ingombro {bb[3]-bb[0]:.0f} x {bb[4]-bb[1]:.0f} x {H + H_BIANCO + H_NERO:.1f} mm, volume {corpo.volume()/1000:.1f} cm3")
        for f in glob.glob(os.path.join(QUI, "parti", f"{nome}_*.stl")): os.remove(f)
        for i, s in enumerate(seg): salva(s, f"{nome}_seg{i:02d}.stl")
        salva(b, f"{nome}_bianco.stl"); salva(n, f"{nome}_nero.stl")
        json.dump({"snodi": [{"padre": s["padre"], "figlio": s["figlio"], "c": list(s["c"])} for s in snodi], "colore": col},
                  open(os.path.join(QUI, "parti", f"{nome}.json"), "w"))
        scrivi_3mf(os.path.join(QUI, "stampa", f"{nome}.3mf"), [(nome, [(c, c, m) for c, m in parti], (0, 0))])

if __name__ == "__main__" and len(sys.argv) == 1:
    main()

# ----------------------------------------------------------------- pose per i rendering
def posa(seg, snodi, angolo_di):
    """Ruota ogni figlio attorno al suo snodo (angolo_di(k, snodo) gradi), a catena."""
    padre_di = {s["figlio"]: (s["padre"], k) for k, s in enumerate(snodi)}
    cache = {}
    def T(i):
        if i in cache: return cache[i]
        if i not in padre_di:
            cache[i] = lambda m: m
        else:
            p, k = padre_di[i]; s = snodi[k]; a = angolo_di(k, s); tp = T(p)
            cache[i] = lambda m, s=s, a=a, tp=tp: tp(ruota_figlio(m, s["c"], a))
        return cache[i]
    return [T(i)(m) for i, m in enumerate(seg)]

def esporta_pose():
    out = os.path.join(QUI, "parti")
    import glob
    for f in glob.glob(os.path.join(out, "posa_*.stl")): os.remove(f)
    seg, sn, b, n = pesciolino()
    for nome, fn in (("dritto", lambda k, s: 0.0), ("piegato", lambda k, s: 20.0 if k < 3 else -18.0)):
        for i, m in enumerate(posa(seg, sn, fn)): salva(m, f"posa_pesce_{nome}_{i:02d}_azzurro.stl")
        salva(b, f"posa_pesce_{nome}_90_bianco.stl"); salva(n, f"posa_pesce_{nome}_91_nero.stl")
    seg, sn, b, n = polpo()
    curl = lambda k, s: [16, 22, 26][k % 3]   # tutti nello stesso verso: girandola
    for nome, fn in (("dritto", lambda k, s: 0.0), ("piegato", curl)):
        for i, m in enumerate(posa(seg, sn, fn)): salva(m, f"posa_polpo_{nome}_{i:02d}_arancio.stl")
        salva(b, f"posa_polpo_{nome}_90_bianco.stl"); salva(n, f"posa_polpo_{nome}_91_nero.stl")

if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "pose":
    esporta_pose()
