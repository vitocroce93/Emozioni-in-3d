#!/usr/bin/env python3
"""Anteprime per la sezione "Compleanno" del sito.

Per ogni modello, età (1-5) e tavolozza (bimba / bimbo) fa un'immagine SENZA nome e senza iniziale:
il nome lo disegna la pagina sopra l'immagine, nei punti che questo script calcola (ancore.json).

  python3 sito_compleanno.py [cartella del sito] [--campioni 64] [--paralleli 4]
"""
import argparse, json, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
from genera import genera, COLORI       # noqa: E402

ETA = ["1", "2", "3", "4", "5"]
TAVOLOZZE = {   # colore del modello -> colore sul sito
    "bimba": {},
    "bimbo": {COLORI["rosa"]: "#A9CBEA", COLORI["lilla"]: "#A6DCCB"},
}
VISTE = {"torta": ("tre_quarti", 18, 1.0), "cubo": ("tre_quarti_alto", 6, 1.0),
         "orsetto": ("tre_quarti", 12, 1.0), "calamita": ("alto", 0, 1.15)}

def arco_su_cilindro(R, zc, larg, alt, n=9):
    s = np.linspace(-larg / 2, larg / 2, n); t = s / R
    riga = lambda z: [[float(R * np.sin(a)), float(-R * np.cos(a)), float(z)] for a in t]
    return {"punti": riga(zc), "su": riga(zc + alt / 2), "giu": riga(zc - alt / 2)}

def arco_su_ellissoide(r, c, zc, larg, alt, sc, n=9):
    def riga(z):
        out = []
        for x in np.linspace(-larg / 2, larg / 2, n):
            k = 1 - (x / r[0]) ** 2 - ((z - c) / r[2]) ** 2
            out.append([float(x * sc), float(-r[1] * np.sqrt(max(k, 0)) * sc), float(z * sc)])
        return out
    return {"punti": riga(zc), "su": riga(zc + alt / 2), "giu": riga(zc - alt / 2)}

def quad(a, b, c, d):
    return {"quad": [list(map(float, p)) for p in (a, b, c, d)]}

# dove sta il nome (e l'iniziale) sui modelli montati, in mm: stessi riquadri che usa genera.py
ANCORE = {
    "torta": {"nome": arco_su_cilindro(30.8, 10.0, 38.0, 9.5)},
    "cubo": {"nome": quad((-19, 5.5, 46.4), (19, 5.5, 46.4), (19, -5.5, 46.4), (-19, -5.5, 46.4)),
             "iniziale": quad((-13, -23.4, 30.5), (13, -23.4, 30.5), (13, -23.4, 9.5), (-13, -23.4, 9.5))},
    "orsetto": {"nome": arco_su_ellissoide((24.7, 22.7, 27.7), 22.0, 24.0, 21.0, 6.5, 1.1)},
    "calamita": {"nome": quad((-17, -4.5, 3.6), (17, -4.5, 3.6), (17, -12.5, 3.6), (-17, -12.5, 3.6))},
}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("sito", nargs="?", default=os.path.join(QUI, "..", "bomboniere-comunione-cresima", "sito"))
    ap.add_argument("--campioni", type=int, default=64)
    ap.add_argument("--paralleli", type=int, default=4)
    ap.add_argument("--oggetti", default=",".join(VISTE))
    ap.add_argument("--eta", default=",".join(ETA))
    a = ap.parse_args()
    dest = os.path.join(a.sito, "img", "compleanno"); os.makedirs(dest, exist_ok=True)
    lav = tempfile.mkdtemp(prefix="compleanno-")
    oggetti, eta = a.oggetti.split(","), a.eta.split(",")
    lavori = []
    for n in eta:
        cart = os.path.join(lav, n)
        for ogg in oggetti:
            genera(ogg, "", "", cart, numero=n, iniziale="")
            json.dump(ANCORE[ogg], open(os.path.join(cart, f"{ogg}_ancore.json"), "w"))
            base = json.load(open(os.path.join(cart, "parti", f"{ogg}_scena.json")))
            for tav, mappa in TAVOLOZZE.items():
                scena = [dict(p, colore=mappa.get(p["colore"], p["colore"])) for p in base]
                f = os.path.join(cart, f"{ogg}_{tav}.json"); json.dump(scena, open(f, "w"))
                vista, rotz, zoom = VISTE[ogg]
                png = os.path.join(cart, f"{ogg}_{tav}_{n}.png")
                lavori.append((png, ["blender", "-b", "-P", os.path.join(QUI, "render.py"), "--", png, f, str(a.campioni),
                                     vista, str(rotz), str(zoom), "900", os.path.join(cart, f"{ogg}_ancore.json")]))
    print(len(lavori), "immagini da fare", flush=True)
    env = dict(os.environ, ALTEZZA="900")
    def fai(l):
        png, cmd = l
        r = subprocess.run(cmd, capture_output=True, text=True, env=env)
        if not os.path.exists(png):
            raise RuntimeError(f"{png}: {r.stdout[-400:]} {r.stderr[-400:]}")
        print("fatto", os.path.basename(png), flush=True)
        return png
    with ThreadPoolExecutor(a.paralleli) as ex:
        fatti = list(ex.map(fai, lavori))
    from PIL import Image
    f_anc = os.path.join(dest, "ancore.json")
    anc = json.load(open(f_anc)) if os.path.exists(f_anc) else {}
    for png in fatti:
        nome = os.path.splitext(os.path.basename(png))[0]
        Image.open(png).convert("RGB").save(os.path.join(dest, nome + ".webp"), quality=82)
        ogg, tav, n = nome.rsplit("_", 2)
        anc.setdefault(ogg, {})[n] = json.load(open(os.path.splitext(png)[0] + ".json"))
    json.dump(anc, open(f_anc, "w"), separators=(",", ":"))
    print("ok", dest)
