#!/usr/bin/env python3
"""Piantina grassa (rosetta tipo echeveria) e terriccio, solo per rendering e vista 3D del sito.
Le misure seguono il vasetto da vivaio di ogni coprivaso: la terra sta 5 mm sotto il bordo del vasetto."""
import os
import numpy as np, trimesh
from genera_vasi import VASETTI, OGGETTI

QUI = os.path.dirname(os.path.abspath(__file__))

def foglia(L, W, T, alzo, giro, r0):
    """foglia carnosa: ellissoide schiacciato e appuntito, con la base sul centro della rosetta"""
    f = trimesh.creation.icosphere(subdivisions=2, radius=1.0)
    v = f.vertices.copy()
    x = v[:, 0]                                    # -1..1 lungo la foglia
    punta = np.clip(1.15 - 0.55 * np.clip(x, 0, 1) ** 2, 0.25, 1.0)   # si stringe verso la punta
    v[:, 1] *= punta; v[:, 2] *= punta
    v[:, 2] += 0.35 * x ** 2                       # leggera conca verso l'alto
    v *= [L / 2, W / 2, T / 2]
    v[:, 0] += L / 2 + r0
    f.vertices = v
    f.apply_transform(trimesh.transformations.rotation_matrix(-np.radians(alzo), [0, 1, 0]))
    f.apply_transform(trimesh.transformations.rotation_matrix(giro, [0, 0, 1]))
    return f

def rosetta(D, H):
    """D = diametro, H = altezza della rosetta"""
    n = 34; oro = np.pi * (3 - np.sqrt(5)); parti = []
    for i in range(n):
        t = 1 - i / (n - 1)                        # 1 = foglie esterne, 0 = cuore
        L = D / 2 * (0.32 + 0.68 * t ** 0.8)
        W = L * (0.62 - 0.12 * t)
        alzo = 12 + 60 * (1 - t) ** 1.2            # le esterne quasi piatte, le interne dritte
        f = foglia(L, W, L * 0.28, alzo, i * oro, r0=D * 0.02 * t)
        f.apply_translation([0, 0, H * 0.18 * (1 - t)])
        parti.append(f)
    return trimesh.util.concatenate(parti)

def pianta_per(oggetto):
    dt, db, h = VASETTI[oggetto]; fondo = OGGETTI[oggetto][3]
    z_terra = fondo + h - 5.0
    terra = trimesh.creation.cylinder(radius=dt / 2 - 1.5, height=3.0, sections=48)
    terra.apply_translation([0, 0, z_terra - 1.5])
    D = dt * 0.86
    p = rosetta(D, D * 0.45); p.apply_translation([0, 0, z_terra - 1.0])
    return p, terra

if __name__ == "__main__":
    os.makedirs(os.path.join(QUI, "parti"), exist_ok=True)
    for ogg in VASETTI:
        p, t = pianta_per(ogg)
        p.export(os.path.join(QUI, "parti", f"pianta_{ogg}.stl")); t.export(os.path.join(QUI, "parti", f"terra_{ogg}.stl"))
        print(ogg, "pianta", np.round(p.extents, 1), "terra a z", round(t.bounds[1][2], 1))
