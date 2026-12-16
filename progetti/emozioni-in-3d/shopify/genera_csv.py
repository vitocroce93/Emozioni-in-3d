#!/usr/bin/env python3
"""CSV prodotti per Shopify (formato di importazione «Prodotti → Importa») + foto pronte da caricare.
Prezzi finali, senza IVA (regime forfettario). Prodotti fatti su ordinazione: nessun magazzino.

Uso:  python3 genera_csv.py                         → CSV senza foto + cartella foto/
      python3 genera_csv.py --prefisso URL          → CSV con le foto (URL = indirizzo di una foto caricata in
                                                     Contenuti → File, tolto il nome del file, es.
                                                     https://cdn.shopify.com/s/files/1/0123/4567/8901/files/)"""
import argparse, csv, json, os, shutil
from PIL import Image, ImageFilter
QUI = os.path.dirname(os.path.abspath(__file__))
SITO = os.path.join(QUI, "..", "bomboniere-comunione-cresima", "sito")
REND = os.path.join(QUI, "..", "bomboniere-comunione-cresima", "rendering")
FOTO = os.path.join(QUI, "foto")
VENDOR = "Emozioni in 3D"
FONDO = "#F3ECE6"          # fondo delle foto con sfondo trasparente (vasi)

COLS = ["Handle", "Title", "Body (HTML)", "Vendor", "Product Category", "Type", "Tags", "Published",
        "Option1 Name", "Option1 Value", "Option2 Name", "Option2 Value", "Option3 Name", "Option3 Value",
        "Variant SKU", "Variant Grams", "Variant Inventory Tracker", "Variant Inventory Qty", "Variant Inventory Policy",
        "Variant Fulfillment Service", "Variant Price", "Variant Compare At Price", "Variant Requires Shipping",
        "Variant Taxable", "Variant Barcode", "Image Src", "Image Position", "Image Alt Text", "Gift Card",
        "SEO Title", "SEO Description", "Variant Image", "Variant Weight Unit", "Status"]

FASCE = [10, 30, 60, 100]
BOMB = [3.90, 3.50, 3.20, 2.90]; CONF = 0.90
MINI = [4.90, 4.50, 4.20, 3.90]; MINIF = [5.90, 5.40, 5.00, 4.60]
CMOD = {"torta": ("Tortina portaconfetti", "Ø 6 × 6,3 cm, si apre dal coperchio", "Glassa che cola, ciuffi di panna e la candelina con l'età.", [5.90, 5.50, 5.20, 4.90], 30),
        "cubo": ("Cubetto dei giochi", "4,6 × 4,6 × 4,7 cm, si apre dal coperchio", "Iniziale, età, cuore e stella sulle facce; il nome sul coperchio.", [5.50, 5.20, 4.90, 4.60], 30),
        "orsetto": ("Orsetto portaconfetti", "5 × 5 × 8 cm (11 cm con il palloncino), la testa si apre", "Il nome sul bavaglino e il palloncino con l'età.", [6.90, 6.50, 6.10, 5.80], 35),
        "calamita": ("Palloncino calamita", "4,6 × 7,4 cm, calamita dietro", "Da attaccare al frigo: l'età e il nome.", [2.90, 2.70, 2.50, 2.30], 12)}
STV = [("origami", "Origami", "Rombi a punta su file sfalsate, come i vasi di carta piegata."),
       ("spirale", "Spirale", "Un poligono a nove lati che ruota salendo: nastri a spirale."),
       ("stella", "Stella", "Stella a otto punte ritorta, con costole profonde."),
       ("cristallo", "Cristallo", "Poche facce grandi, come una gemma."),
       ("origami_spirale", "Origami a spirale", "Le pieghe origami girano attorno al vaso."),
       ("onda", "Onda", "Costole verticali che salgono a zig-zag."),
       ("nido", "Nido d'ape", "Esagoni in rilievo con la punta in alto.")]
COL_BOMB = "oro, argento, rosa, azzurro, lilla"
COL_VASI = "bianco, salvia, rosa cipria, cielo, vaniglia, lilla, albicocca, grigio, terracotta"
eur = lambda x: f"{x:.2f}"

def foto(src, nome, sopra=None):
    """copia/converte la foto in foto/<nome>.jpg e restituisce il nome del file.
    sopra: livello trasparente da sovrapporre (la piantina sopra il vaso)"""
    os.makedirs(FOTO, exist_ok=True)
    im = Image.open(src)
    if sopra:
        im = im.convert("RGBA"); im.alpha_composite(Image.open(sopra).convert("RGBA").resize(im.size))
    if im.mode in ("RGBA", "LA", "P"):
        # sfondo trasparente: fondo caldo chiaro + ombra morbida, così i pezzi bianchi si vedono
        nome += "-v2"
        im = im.convert("RGBA"); a = im.split()[-1]
        W, H = im.size; L = int(max(W, H) * 1.12)
        bg = Image.new("RGB", (L, L), FONDO)
        ombra = Image.new("L", (L, L), 0); ombra.paste(a, ((L - W) // 2 + int(W * .02), (L - H) // 2 + int(H * .03)))
        ombra = ombra.filter(ImageFilter.GaussianBlur(W * .025)).point(lambda v: int(v * .28))
        bg.paste(Image.new("RGB", (L, L), "#8A7A70"), (0, 0), ombra)
        bg.paste(im.convert("RGB"), ((L - W) // 2, (L - H) // 2), a); im = bg
    im.convert("RGB").save(os.path.join(FOTO, nome + ".jpg"), quality=90)
    return nome + ".jpg"

def html(*par, lista=None):
    s = "".join(f"<p>{p}</p>" for p in par)
    if lista: s += "<ul>" + "".join(f"<li>{x}</li>" for x in lista) + "</ul>"
    return s

NEG = os.path.join(QUI, "..", "vasi-geometrici", "rendering", "negozio")

def foto_neg(base, nome):
    """render a colori con ombra (vasi-geometrici/render_negozio.py) sul fondo caldo; ombra alleggerita"""
    os.makedirs(FOTO, exist_ok=True)
    im = Image.open(os.path.join(NEG, base + ".png")).convert("RGBA")
    r, g, b, a = im.split()
    lum = Image.merge("RGB", (r, g, b)).convert("L")
    # dove c'è solo ombra (pixel scuri semitrasparenti) l'ombra si alleggerisce
    a = Image.eval(a, lambda v: v)  # copia
    pa, pl = a.load(), lum.load()
    for y in range(im.height):
        for x in range(im.width):
            if pa[x, y] < 250 and pl[x, y] < 40: pa[x, y] = int(pa[x, y] * 0.55)
    im.putalpha(a)
    bg = Image.new("RGBA", im.size, FONDO); bg.alpha_composite(im)
    nome += "-v3"; bg.convert("RGB").save(os.path.join(FOTO, nome + ".jpg"), quality=90)
    return nome + ".jpg"

PERS = "<p><strong>Personalizzazione:</strong> dopo aver scelto le opzioni, scrivi nei campi qui sotto {campi}. " \
       "Entro 48 ore ti mandiamo la foto della bozza: correzioni gratuite finché non sei soddisfatto.</p>"

def prodotto(righe, handle, titolo, corpo, tipo, tag, opzioni, varianti, immagini, seo):
    """varianti: lista di (valori opzioni, prezzo, grammi, foto variante o None); immagini: [(file, alt)]"""
    for i, (vals, prezzo, grammi, vimg) in enumerate(varianti):
        r = dict.fromkeys(COLS, "")
        r["Handle"] = handle
        for j, (nome, val) in enumerate(zip(opzioni, vals), 1):
            if i == 0: r[f"Option{j} Name"] = nome
            r[f"Option{j} Value"] = val
        if not opzioni: r["Option1 Name"] = "Title" if i == 0 else ""; r["Option1 Value"] = "Default Title"
        r.update({"Variant SKU": f"{handle}-{i + 1:02d}".upper()[:60], "Variant Grams": int(grammi),
                  "Variant Inventory Policy": "continue", "Variant Fulfillment Service": "manual",
                  "Variant Price": eur(prezzo), "Variant Requires Shipping": "TRUE", "Variant Taxable": "FALSE",
                  "Variant Weight Unit": "g", "Variant Image": vimg or ""})
        if i == 0:
            r.update({"Title": titolo, "Body (HTML)": corpo, "Vendor": VENDOR, "Type": tipo, "Tags": ", ".join(tag),
                      "Published": "TRUE", "Gift Card": "FALSE", "SEO Title": seo[0], "SEO Description": seo[1], "Status": "active"})
        righe.append(r)
    immagini = [(f, alt) for f, alt in immagini if f]          # senza prefisso: niente colonne foto
    for k, (f, alt) in enumerate(immagini):
        if k < len(varianti):
            righe[-len(varianti) + k]["Image Src"] = f; righe[-len(varianti) + k]["Image Position"] = k + 1
            righe[-len(varianti) + k]["Image Alt Text"] = alt
        else:
            r = dict.fromkeys(COLS, ""); r.update({"Handle": handle, "Image Src": f, "Image Position": k + 1, "Image Alt Text": alt}); righe.append(r)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--prefisso", default=""); a = ap.parse_args()
    url = lambda f: (a.prefisso.rstrip("/") + "/" + f) if (a.prefisso and f) else ""
    if os.path.isdir(FOTO): shutil.rmtree(FOTO)
    righe = []

    # --- Bomboniere Comunione e Cresima
    mod = json.load(open(os.path.join(SITO, "modelli.json")))
    gruppo = foto(os.path.join(REND, "gruppo.jpg"), "bomboniere-comunione-cresima-gruppo")
    for k, m in mod.items():
        ev = " e ".join(e.capitalize() for e in m["eventi"])
        h = f"bomboniera-{k}"
        f1 = foto(os.path.join(REND, f"{k}.jpg"), h)
        cm = m["misure"].replace(" mm", "").split(" × ")
        mis = f"{float(cm[0]) / 10:.1f} × {float(cm[1]) / 10:.1f} cm".replace(".", ",")
        corpo = html(m["desc"], f"Bomboniera stampata in 3D, personalizzata con nome, data e scritta ({ev.lower()}). "
                     "Si vende in confezioni da 10, 30, 60 o 100 pezzi: più ne prendi, meno costa ogni pezzo.",
                     lista=[f"Misure: {mis}", f"Colori del rilievo: {COL_BOMB}",
                            "Confezione: sacchetto in organza con 5 confetti, oppure senza", "Prezzo finale, nessun costo nascosto"]) + \
            PERS.format(campi="il nome, la data, la scritta (es. Prima Comunione) e il colore")
        var = []
        for q, p in zip(FASCE, BOMB):
            for conf, extra in (("Con sacchetto e confetti", CONF), ("Senza confezione", 0)):
                var.append(((f"{q} pezzi", conf), q * (p + extra), q * (18 + (12 if extra else 0)), None))
        tag = ["bomboniere", *m["eventi"], "religiosa" if m["tipo"] == "religioso" else "non religiosa"]
        prodotto(righe, h, f"Bomboniera {m['nome']} – {ev}", corpo, "Bomboniera", tag, ["Quantità", "Confezione"], var,
                 [(url(f1), f"Bomboniera {m['nome']} stampata in 3D"), (url(gruppo), "Le bomboniere Emozioni in 3D")],
                 (f"Bomboniera {m['nome']} personalizzata – {ev}", f"Bomboniera {m['nome'].lower()} stampata in 3D con nome e data, per {ev.lower()}. Da 10 pezzi."))

    # --- Primo compleanno
    for k, (nome, mis, desc, L, gr) in CMOD.items():
        h = f"compleanno-{k}"; imm = []; var = []
        for per in ("bimba", "bimbo"):
            for eta in "12345":
                f = foto(os.path.join(SITO, "img", "compleanno", f"{k}_{per}_{eta}.webp"), f"{h}-{per}-{eta}")
                imm.append((url(f), f"{nome} {per}, {eta} {'anno' if eta == '1' else 'anni'}"))
                for q, p in zip(FASCE, L):
                    var.append(((per.capitalize(), f"{eta} {'anno' if eta == '1' else 'anni'}", f"{q} pezzi"), q * p, q * gr, url(f)))
        corpo = html(desc, "Bomboniera per il compleanno stampata in 3D nei colori pastello, con il nome del festeggiato e l'età. "
                     "Versione bimba (rosa e lilla) o bimbo (azzurro e menta), da 1 a 5 anni.",
                     lista=[f"Misure: {mis}", "Confezioni da 10, 30, 60 o 100 pezzi, prezzo a scalare"]) + PERS.format(campi="il nome")
        prodotto(righe, h, f"{nome} – Compleanno", corpo, "Bomboniera compleanno", ["bomboniere", "compleanno", "primo compleanno"],
                 ["Versione", "Età", "Quantità"], var, imm,
                 (f"{nome} personalizzato per il compleanno", f"{nome} stampato in 3D con nome ed età, bimba o bimbo. Da 10 pezzi."))

    # --- Vasi geometrici (pezzi singoli)
    V = os.path.join(SITO, "img", "vasi")
    for ogg, nome, mis, prezzo, gr, stili in (
            ("vaso", "Vaso geometrico", "Ø 8–9 × 13 cm", 24, 120, STV + [("cuore", "Cuore", "Visto dall'alto è un cuore.")]),
            ("portapenne", "Portapenne geometrico", "Ø 7–8 × 10 cm", 18, 80, STV),
            ("portacandela", "Portacandela geometrico", "Ø 7 × 5 cm, per lumino LED Ø 39 mm", 12, 50, STV)):
        h = ogg + "-geometrico"; imm, var = [], []
        for k, n, d in stili:
            f = foto_neg(f"{ogg}_{k}", f"{h}-{k}")
            imm.append((url(f), f"{nome} stile {n}")); var.append(((n,), prezzo, gr, url(f)))
        corpo = html(f"{nome} stampato in 3D, in {len(stili)} stili diversi. Bello da solo o in set con gli altri pezzi dello stesso stile.",
                     lista=[f"Misure: {mis}", f"Colori: {COL_VASI}", "Su richiesta: nome o logo inciso", "Nelle foto ogni stile è in un colore diverso: puoi sceglierlo in tutti i colori"]) + PERS.format(campi="il colore (e il nome, se lo vuoi inciso)")
        prodotto(righe, h, nome, corpo, "Casa", ["vasi", "casa", "idee regalo"], ["Stile"], var, imm,
                 (f"{nome} stampato in 3D", f"{nome} in stile origami, spirale, stella, cristallo e altri, in 9 colori."))

    # --- Fioriera (con o senza piantina)
    h = "fioriera-geometrica"; imm, var = [], []
    for k, n, d in STV:
        f0 = foto_neg(f"fioriera_{k}", f"{h}-{k}"); f1 = foto_neg(f"fioriera_{k}_pianta", f"{h}-{k}-pianta")
        imm += [(url(f1), f"Fioriera stile {n} con piantina"), (url(f0), f"Fioriera stile {n}")]
        var += [((n, "Con piantina grassa"), 22 + 3.5, 200, url(f1)), ((n, "Senza piantina"), 22, 110, url(f0))]
    corpo = html("Fioriera geometrica stampata in 3D, per vasetti da 8,5 cm. Con o senza piantina grassa.",
                 lista=["Misure: Ø 10–12 × 8 cm", f"Colori: {COL_VASI}"]) + PERS.format(campi="il colore")
    prodotto(righe, h, "Fioriera geometrica", corpo, "Casa", ["vasi", "casa", "idee regalo"], ["Stile", "Piantina"], var, imm,
             ("Fioriera geometrica stampata in 3D", "Fioriera geometrica per piante grasse, in 7 stili e 9 colori."))

    # --- Mini bomboniere vasetto
    for ogg, h, nome, L, mis, con_pianta in (
            ("mini", "mini-vasetto-bomboniera", "Mini vasetto bomboniera", MINI, "Ø 5 × 7 cm, nome e data incisi", False),
            ("fioriera_mini", "mini-vasetto-piantina", "Mini vasetto con piantina", MINIF, "Ø 7–8 × 5,6 cm, nome e data incisi, vasetto da 5,5 cm", True)):
        imm, var = [], []
        for k, n, d in STV:
            f0 = foto_neg(f"{ogg}_{k}", f"{h}-{k}")
            f1 = foto_neg(f"{ogg}_{k}_pianta", f"{h}-{k}-pianta") if con_pianta else None
            imm.append((url(f1 or f0), f"{nome} stile {n}"))
            for q, p in zip(FASCE, L):
                if con_pianta:
                    var += [((n, f"{q} pezzi", "Con piantina grassa"), q * (p + 1.5), q * 60, url(f1)),
                            ((n, f"{q} pezzi", "Senza piantina"), q * p, q * 30, url(f0))]
                else:
                    var.append(((n, f"{q} pezzi"), q * p, q * 25, url(f0)))
        corpo = html("La bomboniera che cresce: mini vasetto geometrico con nome e data incisi. Perfetto per battesimi, comunioni, matrimoni e lauree.",
                     lista=[f"Misure: {mis}", f"Colori: {COL_VASI}", "Confezioni da 10, 30, 60 o 100 pezzi, prezzo a scalare"]) + \
            PERS.format(campi="il nome, la data e il colore")
        prodotto(righe, h, nome, corpo, "Bomboniera", ["bomboniere", "vasi", "battesimo", "comunione", "cresima"],
                 ["Stile", "Quantità"] + (["Piantina"] if con_pianta else []), var, imm,
                 (f"{nome} personalizzato con nome e data", f"{nome} stampato in 3D con nome e data incisi. Da 10 pezzi."))

    out = os.path.join(QUI, "prodotti_shopify.csv" if a.prefisso else "prodotti_shopify_senza_foto.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, COLS); w.writeheader(); w.writerows(righe)
    n = len({r["Handle"] for r in righe}); v = sum(1 for r in righe if r["Variant Price"])
    print(f"{out}: {n} prodotti, {v} varianti, {len(os.listdir(FOTO))} foto")

if __name__ == "__main__":
    main()
