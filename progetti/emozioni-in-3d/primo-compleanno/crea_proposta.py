#!/usr/bin/env python3
"""Un'unica immagine con le cinque proposte, da mandare (anche su WhatsApp). Uso: python3 crea_proposta.py [nome]"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
QUI = os.path.dirname(os.path.abspath(__file__))
NOME = sys.argv[1] if len(sys.argv) > 1 else "Martina"
FONT = os.path.join(QUI, "font", "Fredoka-SemiBold.woff")
R = os.path.join(QUI, "rendering")
INK, SOFT, BG, CARD = (92, 54, 66), (140, 104, 114), (250, 238, 240), (255, 255, 255)

PROPOSTE = [
    ("torta_pezzi.jpg", "1 · Tortina portaconfetti", "Ø 6 cm · si apre dal coperchio con la candelina"),
    ("cubo_pezzi.jpg", "2 · Cubetto dei giochi", "4,6 cm · “M”, “1”, cuore e stella sulle facce"),
    ("orsetto.jpg", "3 · Orsetto portaconfetti", "8 cm · la testa si apre, tiene il palloncino “1”"),
    ("calamita.jpg", "4 · Palloncino calamita", "4,6 × 7 cm · da attaccare al frigo"),
    (("vasetto_origami.jpg", "vasetto_nido.jpg"), "5 · Mini vasetto con piantina grassa", "7–8 cm · due forme a scelta, nome e scritta incisi"),
]

W, M, G = 1600, 60, 30
CW = (W - 2 * M - G) // 2
f_tit = ImageFont.truetype(FONT, 74); f_sot = ImageFont.truetype(FONT, 34)
f_card = ImageFont.truetype(FONT, 40); f_desc = ImageFont.truetype(FONT, 28)

def ritaglia(p, lato):
    im = Image.open(os.path.join(R, p)).convert("RGB")
    w, h = im.size; s = min(w, h)
    return im.crop(((w - s) // 2, (h - s) // 2, (w + s) // 2, (h + s) // 2)).resize((lato, lato), Image.LANCZOS)

TESTA, PIEDE, TXT = 250, 150, 118
righe = [(PROPOSTE[0], PROPOSTE[1]), (PROPOSTE[2], PROPOSTE[3]), (PROPOSTE[4],)]
H = TESTA + sum((CW + TXT) for _ in righe) + G * len(righe) + PIEDE
tela = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(tela)
d.text((W // 2, 92), f"Il primo compleanno di {NOME}", font=f_tit, fill=INK, anchor="mm")
d.text((W // 2, 172), "Cinque idee per le bomboniere, tutte disegnate da noi", font=f_sot, fill=SOFT, anchor="mm")

y = TESTA
for riga in righe:
    for i, (img, titolo, desc) in enumerate(riga):
        x = M + i * (CW + G)
        larg = CW if len(riga) == 2 else W - 2 * M
        card = Image.new("RGB", (larg, CW + TXT), CARD)
        if isinstance(img, tuple):
            lato = (larg - 20) // 2
            for k, p in enumerate(img):
                card.paste(ritaglia(p, lato).resize((lato, lato)), (k * (lato + 20), (CW - lato) // 2))
        else:
            card.paste(ritaglia(img, CW), (0, 0))
        mask = Image.new("L", card.size, 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, *card.size), 28, fill=255)
        tela.paste(card, (x, y), mask)
        d.text((x + 34, y + CW + 22), titolo, font=f_card, fill=INK)
        d.text((x + 34, y + CW + 74), desc, font=f_desc, fill=SOFT)
    y += CW + TXT + G

logo = Image.open(os.path.join(QUI, "..", "bomboniere-comunione-cresima", "sito", "img", "logo.png")).convert("RGBA")
logo = logo.resize((int(logo.width * 100 / logo.height), 100), Image.LANCZOS)
tela.paste(logo, (W // 2 - logo.width // 2, y + 6), logo)
d.text((W // 2, y + 128), "Colori e scritte si possono cambiare · immagini di anteprima", font=f_desc, fill=SOFT, anchor="mm")
out = os.path.join(R, f"proposta_{NOME.lower()}.jpg")
tela.save(out, quality=90); print(out, tela.size)
