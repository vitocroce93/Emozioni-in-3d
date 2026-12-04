#!/usr/bin/env python3
"""
Emozioni in 3D - Linea "Vasi geometrici".

Ogni vaso è costruito ad anelli: in ogni anello ci sono M punti attorno all'asse, e due anelli vicini
sono uniti da triangoli piatti. Cambiando per ogni anello
  - la rotazione (fase, in frazioni di passo),
  - la distanza dall'asse (profilo + pieghe dentro/fuori),
  - la forma della sezione (poligono, stella...)
si ottengono stili diversi: origami, spirale, stella ritorta, cristallo, origami a spirale.

Il vaso è cavo (parete costante), con fondo pieno e il logo Emozioni in 3D inciso sotto il fondo.

Uso:  python3 genera_vasi.py            -> tutti i modelli
      python3 genera_vasi.py spirale     -> solo quello
"""
import os, sys
import numpy as np
from manifold3d import Manifold, Mesh, JoinType, OpType
QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, "..", "..", "..", "strumenti"))
sys.path.insert(0, os.path.join(QUI, "..", "..", "pinup-cafe", "addobbi-natale"))
from marchio import logo_emozioni                      # noqa: E402
from genera_addobbi import scrivi_3mf, COLORI           # noqa: E402

PARETE, FONDO, INCISIONE_LOGO, LOGO = 2.0, 2.4, 0.6, 34.0

def bombato(u, base=0.78, pancia=1.0, bocca=0.84, dove=0.45):
    """profilo liscio: raggio relativo a quota u (0 = fondo, 1 = bocca)"""
    if u <= dove:
        t = u / dove; return base + (pancia - base) * np.sin(t * np.pi / 2)
    t = (u - dove) / (1 - dove); return pancia + (bocca - pancia) * (1 - np.cos(t * np.pi / 2))

# ------------------------------------------------------------------ i modelli
# ogni modello: M punti per anello, N file, altezza H, raggio R e una funzione anello(i, u, k) -> (fase, raggio per punto)
def origami(i, u, k, M):
    """come la foto: file sfalsate di mezzo passo, alternate fuori / dentro -> rombi a punta"""
    fase = 0.5 * (i % 2)
    piega = 1.0 if i in (0, 10) else (1.10 if i % 2 else 0.94)
    return fase, np.full(M, bombato(u, 0.86, 1.0, 0.9, 0.5) * piega)

def spirale(i, u, k, M):
    """poligono a 9 lati che ruota salendo: le facce diventano nastri a spirale"""
    return i * 0.22, np.full(M, bombato(u, 0.74, 1.0, 0.8, 0.42))

def stella(i, u, k, M):
    """stella a 8 punte ritorta: costole profonde che girano attorno al vaso"""
    r = np.where(k % 2 == 0, 1.0, 0.74)
    return i * 0.12, r * bombato(u, 0.8, 1.0, 0.86, 0.5)

def cristallo(i, u, k, M):
    """poche facce grandi come una gemma: anelli sfalsati, profilo a lanterna"""
    fase = 0.5 * (i % 2)
    return fase, np.full(M, bombato(u, 0.62, 1.0, 0.72, 0.5))

def origami_spirale(i, u, k, M):
    """pieghe origami che girano: rombi disposti su una spirale"""
    fase = 0.5 * (i % 2) + i * 0.32
    piega = 1.0 if i in (0, 12) else (1.09 if i % 2 else 0.95)
    return fase, np.full(M, bombato(u, 0.8, 1.0, 0.86, 0.5) * piega)

MODELLI = {
    #  nome             funzione          M   N   altezza raggio   colore render
    "origami":         (origami,         14, 10, 130.0, 42.0, "#EDEAE4"),
    "spirale":         (spirale,          9, 26, 130.0, 42.0, "#A9C3B0"),
    "stella":          (stella,          16, 30, 120.0, 44.0, "#E8B4B8"),
    "cristallo":       (cristallo,        7,  6, 115.0, 46.0, "#9FB7D1"),
    "origami_spirale": (origami_spirale, 12, 12, 135.0, 40.0, "#E9D8A6"),
}

# ------------------------------------------------------------------ costruzione
def guscio(funz, M, N, H, R):
    verts, anelli, fasi = [], [], []
    k = np.arange(M)
    for i in range(N + 1):
        u = i / N
        fase, r = funz(i, u, k, M)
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
        # B ruota di d passi rispetto ad A: si sposta di passi interi per riallineare gli indici
        s = int(np.floor(d + 1e-9)); d -= s
        if d > 0.5:
            s += 1; d -= 1
        B = B[-s:] + B[:-s] if s else B   # B[j] ora è il punto di B più vicino ad A[j], con -0.5 <= d <= 0.5
        for j in range(M):
            j1 = (j + 1) % M
            if d >= 0:
                tri += [[A[j], A[j1], B[j]], [A[j1], B[j1], B[j]]]
            else:
                tri += [[A[j], B[j1], B[j]], [A[j], A[j1], B[j1]]]
    V = np.array(verts, np.float32); F = np.array(tri, np.uint32)
    m = Manifold(Mesh(vert_properties=V, tri_verts=F))
    if m.status().name != "NoError" or m.volume() <= 0:
        m = Manifold(Mesh(vert_properties=V, tri_verts=F[:, ::-1].copy()))
    assert m.status().name == "NoError" and m.volume() > 0, m.status()
    return m

def vaso(nome):
    funz, M, N, H, R, _ = MODELLI[nome]
    est = guscio(funz, M, N, H, R)
    # cavità: per ogni fetta di 1 mm, la sezione esterna rientrata della parete
    fette = []
    for z in np.arange(FONDO, H, 1.0):
        sez = est.slice(min(z + 0.5, H - 0.01)).offset(-PARETE, JoinType.Miter)
        alto = 10.0 if z + 1.0 >= H else 1.01
        fette.append(Manifold.extrude(sez, alto).translate([0, 0, z]))
    cav = Manifold.batch_boolean(fette, OpType.Add)
    # logo inciso sotto il fondo, specchiato perché si legga girando il vaso
    logo = logo_emozioni(LOGO).mirror([1, 0])
    inc = Manifold.extrude(logo, INCISIONE_LOGO + 0.01).translate([0, 0, -0.01])
    v = est - cav - inc
    pezzi = v.decompose()
    if len(pezzi) > 1:
        v = max(pezzi, key=lambda p: p.volume())
    return v

def salva(nome, v):
    import trimesh
    os.makedirs(os.path.join(QUI, "parti"), exist_ok=True); os.makedirs(os.path.join(QUI, "stampa"), exist_ok=True)
    me = v.to_mesh()
    tm = trimesh.Trimesh(np.asarray(me.vert_properties)[:, :3], np.asarray(me.tri_verts), process=False)
    tm.export(os.path.join(QUI, "parti", f"{nome}.stl"))
    COLORI.update({"bianco": "#F4F4F0"})
    scrivi_3mf(os.path.join(QUI, "stampa", f"vaso_{nome}.3mf"), [(f"vaso_{nome}", [("vaso", "bianco", v)], (0, 0))])
    return tm.is_watertight

if __name__ == "__main__":
    for nome in (sys.argv[1:] or MODELLI):
        v = vaso(nome); bb = v.bounding_box()
        ok = salva(nome, v)
        print(f"{nome:16s} {bb[3]-bb[0]:.0f} x {bb[4]-bb[1]:.0f} x {bb[5]-bb[2]:.0f} mm | {v.volume()/1000:.0f} cm3 "
              f"(~{v.volume()*1.24/1000:.0f} g PLA) | chiuso {ok}")
