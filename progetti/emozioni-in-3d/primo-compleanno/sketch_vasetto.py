#!/usr/bin/env python3
"""Sketch: mini vasetto con piantina grassa della linea "Vasi geometrici", con nome e scritta (solo per l'immagine e il 3MF di prova)."""
import json, os, sys
QUI = os.path.dirname(os.path.abspath(__file__))
VG = os.path.join(QUI, "..", "vasi-geometrici")
sys.path.insert(0, VG)
from genera_vasi import costruisci_adatto, scrivi_3mf          # noqa: E402
from genera import salva_stl, COLORI                            # noqa: E402

stile, nome, riga2 = (sys.argv[1:4] + ["origami", "Martina", "1° compleanno"][len(sys.argv[1:4]):])[:3]
v = costruisci_adatto(stile, "fioriera_mini", nome, riga2)
os.makedirs(os.path.join(QUI, "parti"), exist_ok=True); os.makedirs(os.path.join(QUI, "stampa"), exist_ok=True)
f = os.path.join(QUI, "parti", f"vasetto_{stile}.stl")
tm = salva_stl(v, f)
scrivi_3mf(os.path.join(QUI, "stampa", f"vasetto_{stile}.3mf"), [(f"vasetto_{stile}", [("pezzo", "rosa", v)], (0, 0))])
scena = [{"stl": f, "colore": COLORI["rosa"]},
         {"stl": os.path.abspath(os.path.join(VG, "parti", "pianta_fioriera_mini.stl")), "colore": "#8DB39B"},
         {"stl": os.path.abspath(os.path.join(VG, "parti", "terra_fioriera_mini.stl")), "colore": "#4A3A2E"}]
json.dump(scena, open(os.path.join(QUI, "parti", f"vasetto_{stile}_scena.json"), "w"), indent=1)
print(stile, "misure", [round(x, 1) for x in tm.extents], "chiuso", tm.is_watertight)
