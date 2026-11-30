"""Logo "Emozioni in 3D" come forma 2D (manifold3d.CrossSection), da incidere o mettere in rilievo.

    from marchio import logo_emozioni
    cs = logo_emozioni(34)        # larghezza in mm, centrato nell'origine

Il tratto minimo è 0,5 mm quando il logo è largo 40 mm: sotto i ~28 mm i dettagli
del cuore geometrico diventano troppo fini per un ugello da 0,4.
"""
import json, os
import numpy as np, cv2
from manifold3d import CrossSection, FillRule

_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "loghi")

def logo_emozioni(larghezza):
    info = json.load(open(os.path.join(_DIR, "emozioni_in_3d.json")))
    px, W, H = info["mm_per_px"], info["px_w"], info["px_h"]
    m = (cv2.imread(os.path.join(_DIR, "emozioni_in_3d_unico.png"), 0) > 127).astype(np.uint8)
    cnts, _ = cv2.findContours(m, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
    polys = []
    for c in cnts:
        c = cv2.approxPolyDP(c, 0.7, True).reshape(-1, 2).astype(float)
        if len(c) >= 3:
            polys.append(np.column_stack([(c[:, 0] + 0.5 - W / 2) * px, (H / 2 - c[:, 1] - 0.5) * px]))
    s = larghezza / info["width_mm"]
    return CrossSection(polys, FillRule.EvenOdd).scale([s, s])
