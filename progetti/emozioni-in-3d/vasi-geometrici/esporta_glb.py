#!/usr/bin/env python3
"""Modelli 3D leggeri (glTF salvato come .json) per la vista che si gira col dito sul sito.
Vaso alleggerito (facce piatte mantenute), materiale "pla" colorabile dalla pagina, e per i coprivasi
anche piantina e terriccio. Uso: python3 esporta_glb.py <cartella di uscita>"""
import os, sys, json, struct, base64
import numpy as np, trimesh
from trimesh.visual.material import PBRMaterial
QUI = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(QUI, "glb")
os.makedirs(OUT, exist_ok=True)
STILI = ["origami", "spirale", "stella", "cristallo", "origami_spirale", "onda", "nido"]
OGG = {"vaso": "vaso_{}", "portapenne": "portapenne_{}", "portacandela": "portacandela_{}",
       "mini": "mini_vuoto_{}", "fioriera": "fioriera_{}", "fioriera_mini": "fioriera_mini_vuoto_{}"}
A_Y_SU = trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0]) @ np.diag([0.001, 0.001, 0.001, 1])

def pezzo(mesh, nome, colore, rug, facce, piatto=True):
    if len(mesh.faces) > facce:
        mesh = mesh.simplify_quadric_decimation(face_count=facce)
    mesh = mesh.copy(); mesh.apply_transform(A_Y_SU)
    if piatto:
        mesh.unmerge_vertices()          # ogni faccia i suoi vertici: spigoli netti, niente sfumature
    mesh.visual = trimesh.visual.TextureVisuals(material=PBRMaterial(name=nome, baseColorFactor=colore,
                                                 metallicFactor=0.0, roughnessFactor=rug))
    return mesh

def esporta(nome_file, stl, tipo_pianta=None):
    sc = trimesh.Scene()
    v = trimesh.load(os.path.join(QUI, "parti", stl + ".stl"))
    sc.add_geometry(pezzo(v, "pla", [0.95, 0.94, 0.92, 1.0], 0.55, 7000), geom_name="vaso")
    if tipo_pianta:
        p = trimesh.load(os.path.join(QUI, "parti", f"pianta_{tipo_pianta}.stl"))
        t = trimesh.load(os.path.join(QUI, "parti", f"terra_{tipo_pianta}.stl"))
        sc.add_geometry(pezzo(p, "pianta", [0.17, 0.32, 0.22, 1.0], 0.6, 5000, piatto=False), geom_name="pianta")
        sc.add_geometry(pezzo(t, "terra", [0.24, 0.18, 0.13, 1.0], 0.95, 200), geom_name="terra")
    dest = os.path.join(OUT, nome_file + ".json")
    salva_json(sc.export(file_type="glb"), dest)
    return os.path.getsize(dest)

def salva_json(glb, dest):
    """Il sito non puo' servire .glb: si salva come glTF in .json col buffer in base64.
    La pagina lo ricompone in un .glb in memoria (blob:) prima di darlo al visualizzatore."""
    n = struct.unpack("<I", glb[12:16])[0]; j = json.loads(glb[20:20 + n])
    o = 20 + n; bn = struct.unpack("<I", glb[o:o + 4])[0]
    j["buffers"][0]["uri"] = "data:application/octet-stream;base64," + base64.b64encode(glb[o + 8:o + 8 + bn]).decode()
    with open(dest, "w") as f: json.dump(j, f, separators=(",", ":"))

if __name__ == "__main__":
    tot = 0
    for o, schema in OGG.items():
        for s in STILI:
            tot += esporta(f"{o}_{s}", schema.format(s), o if o.startswith("fioriera") else None)
    import shutil
    shutil.copy(os.path.join(QUI, "..", "cuore-vaso", "parti", "cuore_geometrico.stl"), os.path.join(QUI, "parti", "vaso_cuore.stl"))
    tot += esporta("vaso_cuore", "vaso_cuore")
    print(f"{len(os.listdir(OUT))} modelli, {tot/1e6:.1f} MB in tutto")
