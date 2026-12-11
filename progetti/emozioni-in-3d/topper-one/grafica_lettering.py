#!/usr/bin/env python3
"""Tavola di prova lettering per il topper torta «ONE» (solo grafica, niente 3MF)."""
import os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F = os.environ.get("FONTS", "/tmp/claude-0/s/670722312429/scratchpad/fonts")
QUI = os.path.dirname(os.path.abspath(__file__))
FRED = os.path.join(QUI, "..", "primo-compleanno", "font", "Fredoka-SemiBold.woff")
f = lambda n, w="400": f"{F}/{n}/package/files/{n}-latin-{w}-normal.woff"
OPZ = [  # (numero, nome, font, testo, colore lettere)
    ("1", "Pacifico", f("pacifico"), "one", "#F28DB2"),
    ("2", "Lobster", f("lobster"), "One", "#E8B931"),
    ("3", "Great Vibes", f("great-vibes"), "One", "#C9A227"),
    ("4", "Dancing Script", f("dancing-script", "700"), "one", "#7FC8E8"),
    ("5", "Cookie", f("cookie"), "One", "#B07CC6"),
    ("6", "Fredoka", FRED, "ONE", "#F28DB2"),
    ("7", "Chewy", f("chewy"), "ONE", "#7FC8E8"),
    ("8", "Baloo", f("baloo-2", "700"), "ONE", "#E8B931"),
]
PW, PH = 700, 600

def pannello(num, nome, font, testo, col):
    S = 3; W, H = PW * S, PH * S
    fnt = ImageFont.truetype(font, 400 * S // 2)
    # misura e scala il testo per stare in 560 px di larghezza
    tmp = Image.new("L", (W * 2, H)); d = ImageDraw.Draw(tmp); bb = d.textbbox((0, 0), testo, font=fnt)
    k = min(560 * S / (bb[2] - bb[0]), 250 * S / (bb[3] - bb[1]))
    fnt = ImageFont.truetype(font, int(400 * S // 2 * k))
    t = Image.new("L", (W, H)); d = ImageDraw.Draw(t); bb = d.textbbox((0, 0), testo, font=fnt)
    x = (W - (bb[2] - bb[0])) // 2 - bb[0]; y = 70 * S - bb[1]
    d.text((x, y), testo, font=fnt, fill=255)
    m = np.array(t)
    r = 16 * S   # bordo bianco ≈ 4 mm su un topper largo 15 cm
    base = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
    base = cv2.morphologyEx(base, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31 * S, 31 * S)))
    ys, xs = np.nonzero(base); fondo = ys.max(); xa, xb = xs.min(), xs.max()
    for cx in (xa + (xb - xa) * 0.3, xa + (xb - xa) * 0.7):   # due stecchini
        cx = int(cx); col_base = base[:, cx - 9 * S: cx + 9 * S]
        top = np.nonzero(col_base.max(1))[0].max() - 20 * S
        cv2.rectangle(base, (cx - 9 * S, top), (cx + 9 * S, H - 40 * S), 255, -1)
        cv2.circle(base, (cx, H - 40 * S), 9 * S, 255, -1)
    img = Image.new("RGB", (W, H), "#EFE9E2")
    ombra = Image.fromarray(base).filter(ImageFilter.GaussianBlur(10 * S))
    img.paste(Image.new("RGB", (W, H), "#B9B0A6"), (8 * S, 10 * S), ombra)
    img.paste(Image.new("RGB", (W, H), "#FFFFFF"), (0, 0), Image.fromarray(base))
    img.paste(Image.new("RGB", (W, H), col), (0, 0), t)
    img = img.resize((PW, PH), Image.LANCZOS)
    d = ImageDraw.Draw(img); lab = ImageFont.truetype(FRED, 30)
    d.text((24, PH - 50), f"{num} · {nome}", font=lab, fill="#5A524A")
    return img

ims = [pannello(*o) for o in OPZ]
tav = Image.new("RGB", (PW * 4 + 50, PH * 2 + 140), "#F7F3EE")
d = ImageDraw.Draw(tav)
d.text((30, 25), "Topper torta «ONE» — prove di lettering", font=ImageFont.truetype(FRED, 52), fill="#3E3832")
for i, im in enumerate(ims):
    tav.paste(im, (10 + (i % 4) * (PW + 10), 110 + (i // 4) * (PH + 10)))
os.makedirs(os.path.join(QUI, "anteprime"), exist_ok=True)
tav.save(os.path.join(QUI, "anteprime", "lettering_one.png"))
print(tav.size)
