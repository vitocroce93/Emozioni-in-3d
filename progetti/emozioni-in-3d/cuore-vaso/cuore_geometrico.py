#!/usr/bin/env python3
"""
Emozioni in 3D - Vaso GEOMETRICO a cuore (stile origami / low-poly).

Visto dall'alto è un cuore. Le pareti salgono bombate (strette alla base, larghe al centro,
rientranti alla bocca) e sono fatte di anelli di triangoli piatti: ogni anello è sfalsato di mezzo
passo rispetto a quello sotto e gli anelli alterni sporgono / rientrano, così le facce formano le
pieghe a zig-zag tipiche dei vasi geometrici. Sul fianco una faccia piatta con il logo
Emozioni in 3D inciso in rientranza.

Uso: python3 cuore_geometrico.py [--larghezza 100] [--altezza 92] [--anelli 8] [--punti 18] [--piega 0.12] [--logo 28]
"""
import argparse, os, sys
import numpy as np
from manifold3d import Manifold, Mesh, CrossSection, JoinType
QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, "..", "..", "..", "strumenti"))
sys.path.insert(0, os.path.join(QUI, "..", "..", "pinup-cafe", "addobbi-natale"))
from marchio import logo_emozioni                      # noqa: E402
from genera_addobbi import scrivi_3mf, COLORI           # noqa: E402
R = JoinType.Round

ap = argparse.ArgumentParser()
ap.add_argument("--larghezza", type=float, default=100.0)
ap.add_argument("--altezza", type=float, default=92.0)
ap.add_argument("--anelli", type=int, default=8, help="file di triangoli in altezza")
ap.add_argument("--punti", type=int, default=18, help="vertici per anello (triangoli per giro)")
ap.add_argument("--piega", type=float, default=0.12, help="sporgenza/rientranza degli anelli alterni")
ap.add_argument("--parete", type=float, default=2.2)
ap.add_argument("--fondo", type=float, default=2.6)
ap.add_argument("--logo", type=float, default=28.0, help="larghezza del logo in mm")
ap.add_argument("--incisione", type=float, default=0.9)
ap.add_argument("--uscita", default="cuore_geometrico")
a = ap.parse_args()

# --- cuore in pianta (XY): punta verso -Y, lobi verso +Y; campionato a passo costante sul bordo
t = np.linspace(0, 2 * np.pi, 4000, endpoint=False)
hx = 16 * np.sin(t) ** 3
hy = 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)
s = a.larghezza / (hx.max() - hx.min()); hx, hy = hx * s, hy * s
hy -= (hy.max() + hy.min()) / 2
cuore = np.column_stack([hx, hy])
seg = np.linalg.norm(np.diff(np.vstack([cuore, cuore[:1]]), axis=0), axis=1)
L = np.concatenate([[0], np.cumsum(seg)])
def sul_bordo(frazioni):
    """punti del cuore alle frazioni di perimetro date (0 = incavo in alto, al centro dei lobi)"""
    q = (np.asarray(frazioni) % 1.0) * L[-1]
    return np.column_stack([np.interp(q, L, np.append(cuore[:, k], cuore[0, k])) for k in (0, 1)])

def profilo(z):
    """scala della pianta in funzione dell'altezza: base stretta, pancia, bocca che rientra"""
    u = z / a.altezza
    return 0.74 + 0.30 * np.sin(np.pi * np.clip(u * 0.92 + 0.04, 0, 1)) ** 0.8

# --- mesh esterna: anelli sfalsati, alterni fuori/dentro
N, M = a.anelli, a.punti
zs = np.linspace(0, a.altezza, N + 1)
verts, anelli = [], []
for i, z in enumerate(zs):
    fr = (np.arange(M) + (0.5 if i % 2 else 0.0)) / M
    p = sul_bordo(fr) * profilo(z)
    if 0 < i < N:
        p = p * (1 + (a.piega if i % 2 else -a.piega * 0.6))
    anelli.append(list(range(len(verts), len(verts) + M)))
    verts += [(x, y, z) for x, y in p]
# tappi piatti sopra e sotto (poi la bocca viene scavata): centro di ogni tappo
c0 = len(verts); verts.append((0, 0, 0)); c1 = len(verts); verts.append((0, 0, a.altezza))
tri = []
for k in range(M):
    tri.append([c0, anelli[0][(k + 1) % M], anelli[0][k]])
    tri.append([c1, anelli[-1][k], anelli[-1][(k + 1) % M]])
for i in range(N):
    A, B = anelli[i], anelli[i + 1]
    for k in range(M):
        if i % 2 == 0:     # l'anello sopra è sfalsato di +mezzo passo
            tri.append([A[k], A[(k + 1) % M], B[k]]); tri.append([A[(k + 1) % M], B[(k + 1) % M], B[k]])
        else:              # l'anello sopra è allineato a quello sotto-sotto: sfalsato di -mezzo passo
            tri.append([A[k], B[(k + 1) % M], B[k]]); tri.append([A[k], A[(k + 1) % M], B[(k + 1) % M]])
V = np.array(verts, np.float32); F = np.array(tri, np.uint32)
esterno = Manifold(Mesh(vert_properties=V, tri_verts=F))
if esterno.status().name != "NoError" or esterno.volume() <= 0:
    esterno = Manifold(Mesh(vert_properties=V, tri_verts=F[:, ::-1].copy()))
assert esterno.status().name == "NoError" and esterno.volume() > 0, esterno.status()

# --- cavità: per ogni fetta di 1 mm, il cuore della mesh esterna rientrato della parete
fette = []
for z in np.arange(a.fondo, a.altezza + 1.0, 1.0):
    sez = esterno.slice(min(z + 0.5, a.altezza - 0.01)).offset(-a.parete, R)
    if z + 1.0 >= a.altezza:   # ultima fetta: esce dalla bocca
        fette.append(Manifold.extrude(sez, 10).translate([0, 0, z]))
    else:
        fette.append(Manifold.extrude(sez, 1.01).translate([0, 0, z]))
cavita = Manifold.batch_boolean(fette, __import__("manifold3d").OpType.Add)

# --- pannello a rombo incassato sul fianco destro (+X, sul lobo) con il logo inciso
ZC = a.altezza * 0.5
pts = np.vstack(esterno.slice(ZC).to_polygons())
yc, zc = pts[np.argmax(pts[:, 0]), 1], ZC
x_max = pts[:, 0].max()
logo = logo_emozioni(a.logo)
lb2 = logo.bounds()
# rombo allungato (esagono a punta) che contiene il logo con margine
hw, hh = (lb2[2] - lb2[0]) / 2 + 3.0, (lb2[3] - lb2[1]) / 2 + 3.5
rombo = CrossSection([np.array([(-hw - hh * 0.45, 0), (-hw, -hh), (hw, -hh), (hw + hh * 0.45, 0), (hw, hh), (-hw, hh)])])
# il piano del pannello va sotto la superficie in tutto il rombo, con 1 mm di gradino minimo
def faccia_a(xp):
    t = esterno ^ Manifold.cube([0.2, 400, 400]).translate([xp - 0.1, -200, -200])
    return t.translate([-xp, -yc, -zc]).rotate([0, 0, -90]).rotate([-90, 0, 0]).project()
X_TAV = x_max - 2.0
while (logo.offset(1.5, R) - faccia_a(X_TAV)).area() > 0.5 and x_max - X_TAV < 12:
    X_TAV -= 0.5
# prisma del rombo: x logo -> Y, y logo -> Z, estrusione -> X
# pareti del pannello inclinate a 45 gradi: si stampa senza sbalzi
prisma = Manifold.batch_hull([Manifold.extrude(rombo, 0.01), Manifold.extrude(rombo.offset(14, JoinType.Miter), 0.01).translate([0, 0, 14])])
prisma = prisma.rotate([90, 0, 90]).translate([X_TAV, yc, zc])
esterno = esterno - prisma
print(f"pannello a {x_max - X_TAV:.1f} mm sotto la punta della piega, logo {a.logo:.0f} mm")
inc = Manifold.extrude(logo, a.incisione + 0.01).rotate([90, 0, 90]).translate([X_TAV - a.incisione, yc, zc])
tav = Manifold.extrude(rombo, 0.2).rotate([90, 0, 90]).translate([X_TAV - 0.1, yc, zc])
# dietro la faccia piatta la parete resta piena: parete + incisione
cavita = cavita - Manifold.extrude(rombo.offset(a.parete + 4.5, R), 60).rotate([90, 0, 90]).translate([X_TAV - a.parete - a.incisione, yc, zc])
vaso = esterno - cavita - inc
bb = vaso.bounding_box()
pezzi = vaso.decompose()
if len(pezzi) > 1:
    vaso = max(pezzi, key=lambda m: m.volume())
print(f"{N} anelli x {M} punti | ingombro {bb[3]-bb[0]:.1f} x {bb[4]-bb[1]:.1f} x {bb[5]-bb[2]:.1f} mm | volume {vaso.volume()/1000:.1f} cm3 "
      f"| pezzi {len(pezzi)} | stato {vaso.status().name}")
lb = inc.bounding_box(); tb = tav.bounding_box()
print(f"logo y {lb[1]:.1f}..{lb[4]:.1f} z {lb[2]:.1f}..{lb[5]:.1f} | faccia piatta y {tb[1]:.1f}..{tb[4]:.1f} z {tb[2]:.1f}..{tb[5]:.1f}")
import trimesh
me = vaso.to_mesh()
tm = trimesh.Trimesh(np.asarray(me.vert_properties)[:, :3], np.asarray(me.tri_verts), process=False)
tm.export(os.path.join(QUI, "parti", f"{a.uscita}.stl"))
COLORI.update({"bianco": "#F4F4F0"})
scrivi_3mf(os.path.join(QUI, "stampa", f"{a.uscita}.3mf"), [(a.uscita, [("vaso", "bianco", vaso)], (0, 0))])
print("chiuso:", tm.is_watertight)
