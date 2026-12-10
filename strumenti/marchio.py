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


def incidi_marchio(corpo, zona, larg_max=34.0, larg_min=14.0, prof=0.6, evita=None, vicino=(0.0, 0.0), passo=1.0):
    """Incide il marchio sulla faccia a z=0 (quella sul piatto), specchiato perché si legga
    guardando il pezzo da sotto. Cerca la larghezza più grande (da larg_max a larg_min) e la
    posizione più vicina a `vicino` in cui il marchio, con 1,5 mm di margine, sta tutto dentro
    `zona` (CrossSection) senza toccare `evita`. Se non c'è posto restituisce il pezzo com'è."""
    from manifold3d import Manifold, JoinType
    dentro = zona.offset(-1.5, JoinType.Round)
    if evita is not None:
        dentro = dentro - evita.offset(1.5, JoinType.Round)
    b = zona.bounds()
    punti = sorted(((x, y) for x in np.arange(b[0], b[2], passo) for y in np.arange(b[1], b[3], passo)),
                   key=lambda p: (p[0] - vicino[0]) ** 2 + (p[1] - vicino[1]) ** 2)
    larg = larg_max
    while larg >= larg_min:
        lg = logo_emozioni(larg).mirror([1, 0])
        ingombro = lg.hull()
        for x, y in punti:
            if (ingombro.translate([x, y]) - dentro).area() < 1e-6:
                return corpo - Manifold.extrude(lg.translate([x, y]), prof + 0.01).translate([0, 0, -0.01])
        larg -= 2.0
    print("marchio: nessun posto libero")
    return corpo
