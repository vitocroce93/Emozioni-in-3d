#!/usr/bin/env python3
"""
Emozioni in 3D - Cuore a vaso con texture cubica e logo inciso.

Cuore in piedi, bombato davanti e dietro (spessore "gonfio" che cresce verso il centro),
cavo, con apertura in alto tra i lobi e fondo piatto. La superficie esterna è rivestita di
cubetti allineati a una griglia (dimensioni leggermente casuali): la forma resta bombata ma la
pelle è "cubica". Sul davanti una zona liscia con il logo Emozioni in 3D inciso (in rientranza).

Uso: python3 genera_cuore_vaso.py [--larghezza 92] [--cubo 4.2] [--nome "Sofia"]
"""
import argparse, os, sys
import numpy as np, cv2
from skimage.measure import marching_cubes
from manifold3d import Manifold, Mesh, CrossSection, JoinType

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, "..", "..", "..", "strumenti"))
sys.path.insert(0, os.path.join(QUI, "..", "..", "pinup-cafe", "addobbi-natale"))
from marchio import logo_emozioni                      # noqa: E402
from genera_addobbi import scrivi_3mf, COLORI           # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--larghezza", type=float, default=92.0)
ap.add_argument("--profondita", type=float, default=62.0)
ap.add_argument("--cubo", type=float, default=3.4)
ap.add_argument("--parete", type=float, default=2.2)
ap.add_argument("--incisione", type=float, default=0.9)
ap.add_argument("--seme", type=int, default=7)
a = ap.parse_args()

RES = 0.45                     # mm per cella per la superficie liscia
T = a.profondita / 2

# --- cuore 2D (piano XZ) e mappa delle distanze dal bordo
t = np.linspace(0, 2 * np.pi, 800)
hx = 16 * np.sin(t) ** 3
hz = 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)
s = a.larghezza / (hx.max() - hx.min())
hx, hz = hx * s, hz * s * 1.22            # più alto che largo: più "vaso"
hz -= hz.min()                                           # punta a z=0
PXM = 0.2                                                # mm per pixel della mappa
W, Hh = int((hx.max() - hx.min()) / PXM) + 40, int(hz.max() / PXM) + 40
ox, oz = hx.min() - 20 * PXM, -20 * PXM
mask = np.zeros((Hh, W), np.uint8)
pts = np.column_stack([(hx - ox) / PXM, (Hh - 1) - (hz - oz) / PXM]).astype(np.int32)
cv2.fillPoly(mask, [pts], 1)
dist = cv2.distanceTransform(mask, cv2.DIST_L2, 5) * PXM          # mm dal bordo
DC = dist.max()

def d_at(x, z):
    i = np.clip(((Hh - 1) - (z - oz) / PXM).astype(int), 0, Hh - 1)
    j = np.clip(((x - ox) / PXM).astype(int), 0, W - 1)
    return dist[i, j]

def campo(x, y, z, rientro=0.0):
    """>0 dentro il cuore gonfio, rientrato di 'rientro' mm (approssimato)."""
    d = d_at(x, z) - rientro
    h = (T - rientro) * np.sqrt(np.clip(d / (DC - rientro), 0, 1))
    return np.where(d > 0, h - np.abs(y), -1.0)

def solido(rientro=0.0, res=RES):
    xs = np.arange(hx.min() - 2, hx.max() + 2, res)
    ys = np.arange(-T - 2, T + 2, res)
    zs = np.arange(-1, hz.max() + 2, res)
    X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij")
    F = campo(X, Y, Z, rientro)
    v, f, _, _ = marching_cubes(F, 0.0, spacing=(res, res, res))
    v += np.array([xs[0], ys[0], zs[0]])
    m = Manifold(Mesh(vert_properties=v.astype(np.float32), tri_verts=f.astype(np.uint32)))
    if m.volume() < 0:
        m = Manifold(Mesh(vert_properties=v.astype(np.float32), tri_verts=f[:, ::-1].astype(np.uint32)))
    return m

# --- quote: fondo tagliato dove il cuore è largo ~45% , apertura in alto
larg = lambda z: (d_at(np.linspace(hx.min(), hx.max(), 600), np.full(600, z)) > 0).sum() * (hx.max() - hx.min()) / 600
Z_TAGLIO = next(z for z in np.arange(0, hz.max(), 0.5) if larg(z) >= 0.26 * a.larghezza)
Z_TOP = hz.max()
Z_APERTURA = Z_TOP - 0.20 * (Z_TOP - Z_TAGLIO)               # da qui in su la cavità esce: bocca del vaso

corpo = solido(0.0)
cavita = solido(a.parete)
sotto_pelle = solido(a.incisione)
fondo = Manifold.cube([400, 400, Z_TAGLIO + 2.4]).translate([-200, -200, -1])
cavita = cavita - fondo                                         # fondo pieno 2,4 mm
# bocca ovale nell'incavo tra i due lobi: i lobi restano chiusi e bombati
z_incavo = float(hz[np.argmin(np.abs(hx[: len(hx) // 2]))]) if False else None
xs_c = np.zeros(1); zs_c = np.arange(Z_TAGLIO, Z_TOP + 1, 0.2)
z_incavo = float(zs_c[(d_at(np.zeros(len(zs_c)), zs_c) > 0)].max())      # quota del cuore lungo l'asse centrale
# raggio della bocca in profondità: deve restare dentro lo spessore del cuore all'altezza dell'incavo
z_b = z_incavo - 4.0
h_b = T * np.sqrt(np.clip(d_at(np.zeros(1), np.array([z_b]))[0] / DC, 0, 1))
BOCCA_X, BOCCA_Y = 0.15 * a.larghezza, max(4.0, h_b - a.parete - 2.0)
bocca = Manifold.extrude(CrossSection.circle(1.0, 64).scale([BOCCA_X, BOCCA_Y]), 80).translate([0, 0, z_b])
print(f"bocca ovale {2*BOCCA_X:.0f} x {2*BOCCA_Y:.0f} mm")
cavita = cavita + bocca

# --- texture cubica: cubetti sulle celle della griglia vicine alla superficie
rng = np.random.default_rng(a.seme)
v = a.cubo
gx = np.arange(np.floor((hx.min() - 3) / v) * v, hx.max() + 3, v) + v / 2
gy = np.arange(np.floor((-T - 3) / v) * v, T + 3, v) + v / 2
gz = np.arange(np.floor(Z_TAGLIO / v) * v, Z_TOP + 3, v) + v / 2
X, Y, Z = np.meshgrid(gx, gy, gz, indexing="ij")
F = campo(X, Y, Z)
# zona liscia per il logo sul davanti (y<0)
ZC = Z_TAGLIO + 0.46 * (Z_TOP - Z_TAGLIO)
PAN_W, PAN_H = 42.0, 31.0
pannello = ((X / (PAN_W / 2)) ** 2 + ((Z - ZC) / (PAN_H / 2)) ** 2 < 1) & (Y < 0)
# un cubetto si tiene solo se "a cavallo" della superficie: alcuni spigoli dentro e altri fuori
K = v * rng.uniform(0.80, 0.97, X.shape)
dentro_n = np.zeros(X.shape, int)
for sx in (-1, 1):
    for sy in (-1, 1):
        for sz in (-1, 1):
            dentro_n += campo(X + sx * K * 0.45, Y + sy * K * 0.45, Z + sz * K * 0.45) > 0
dentro_n += (campo(X, Y, Z) > 0)
vicino = (dentro_n >= 2) & (dentro_n <= 7) & ~pannello & (Z > Z_TAGLIO + v * 0.3)
cubi = [Manifold.cube([float(k)] * 3, center=True).translate([float(x), float(y), float(z)])
        for x, y, z, k in zip(X[vicino], Y[vicino], Z[vicino], K[vicino])]
pelle_cubica = Manifold.batch_boolean(cubi, __import__("manifold3d").OpType.Add)
taglio_sotto = Manifold.cube([400, 400, Z_TAGLIO + 1]).translate([-200, -200, -1 - 0.0])
esterno = (corpo + pelle_cubica) - Manifold.cube([400, 400, 400]).translate([-200, -200, -400 + Z_TAGLIO])

# --- logo inciso nella zona liscia
logo = logo_emozioni(34.0).translate([0, ZC])
prisma = Manifold.extrude(logo, 200).rotate([90, 0, 0])            # verso -Y (davanti)
incisione = (corpo - sotto_pelle) ^ prisma ^ Manifold.cube([400, 400, 400]).translate([-200, -400, -100])
vaso = esterno - cavita - incisione
# pezzetti staccati (cubetti tagliati dalla bocca del vaso): si tiene solo il pezzo principale
pezzi = sorted(vaso.decompose(), key=lambda m: -m.volume())
scarti = sum(m.volume() for m in pezzi[1:])
print(f"pezzetti staccati eliminati: {len(pezzi) - 1} ({scarti:.1f} mm3), il più grande {pezzi[1].volume() if len(pezzi) > 1 else 0:.1f} mm3")
vaso = pezzi[0].translate([0, 0, -Z_TAGLIO])

b = vaso.bounding_box()
print(f"cubetti: {len(cubi)} | ingombro {b[3]-b[0]:.1f} x {b[4]-b[1]:.1f} x {b[5]-b[2]:.1f} mm | volume {vaso.volume()/1000:.1f} cm3 "
      f"(~{vaso.volume()*1.24/1000:.0f} g pieno) | componenti {len(vaso.decompose())} | stato {vaso.status().name}")
import trimesh
me = vaso.to_mesh()
tm = trimesh.Trimesh(np.asarray(me.vert_properties)[:, :3], np.asarray(me.tri_verts), process=False)
tm.export(os.path.join(QUI, "parti", "cuore_vaso.stl"))
COLORI.update({"bianco": "#F4F4F0"})
scrivi_3mf(os.path.join(QUI, "stampa", "cuore_vaso.3mf"), [("cuore_vaso", [("vaso", "bianco", vaso)], (0, 0))])
print("chiuso:", tm.is_watertight)
