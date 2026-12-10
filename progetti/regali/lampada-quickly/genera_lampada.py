#!/usr/bin/env python3
"""
Lampada «QUICKLY»: la lampada È la scritta, lunga 25 cm (quasi tutto il piatto della P2S).

Pezzi (nessun supporto):
  guscio    nero. Un blocco unico quasi rettangolare che sui bordi segue il profilo della scritta.
            Il frontale ha i buchi esattamente a forma di lettera; dietro è vuoto
            per i LED. Si stampa col frontale sul piatto.
  lettere   arancioni, sottili (1,2 mm) perché lascino passare la luce. Entrano nei buchi del
            frontale e restano a filo; dietro hanno un bordino che le ferma. Si stampano col
            frontale sul piatto, un colore solo.
  retro     nero, chiude il guscio. Ha il foro per il cavo USB e 2 asole per appenderla.
Dentro: un filo LED a micro-led (filo di rame, USB), che passa ovunque e fa una luce uniforme.

Uso: python3 genera_lampada.py [--testo QUICKLY] [--lungo 250]
"""
import argparse, json, os, sys
from manifold3d import Manifold, CrossSection, JoinType, OpType, set_circular_segments
QUI = os.path.dirname(os.path.abspath(__file__))
COMP = os.path.join(QUI, "..", "..", "emozioni-in-3d", "primo-compleanno")
sys.path.insert(0, COMP)
from genera import testo_2d, scrivi_3mf, COLORI, salva_stl   # noqa: E402
from marchio import incidi_marchio   # noqa: E402
set_circular_segments(64)
R = JoinType.Round
FONT = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
COLORI.update({"arancione": "#F07A1E", "nero": "#1C1C1C"})

BORDO = 6.5        # bordo nero attorno alle lettere (unisce le lettere tra loro)
PARETE = 2.0       # pareti del guscio
FRONTALE = 2.0     # spessore del frontale nero
PROF = 26.0        # profondità totale del guscio (frontale compreso)
LETT, FLANGIA, FL_LARGA = 1.2, 0.8, 1.2   # lettera arancione: spessore, bordino dietro e quanto sporge
GIOCO = 0.15       # gioco lettera / buco, per lato
RETRO, LABBRO = 2.0, 4.0
GRASSETTO = 0.8
CODA_SPESS, CODA_DA, CODA_A = 0.6, 0.2, 0.56   # coda della Q: spessore (× la I), inizio e fine (× la Q)
ALTO_TOT = 75.0    # altezza totale dell'insegna (mm)
BORDO_V = 6.5      # bordo nero sopra e sotto le lettere
SPAZIO = 3.0       # spazio tra una lettera e l'altra (il carattere originale le tiene più larghe)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--testo", default="QUICKLY"); ap.add_argument("--lungo", type=float, default=250.0)
    a = ap.parse_args()
    # lettere più vicine e allungate in verticale (stile condensato da insegna), così con 25 cm di
    # lunghezza l'insegna arriva ad ALTO_TOT di altezza
    grezzo = sorted(testo_2d(a.testo, FONT, 10000, 40.0).decompose(), key=lambda c: c.bounds()[0])
    T = a.lungo - 2 * (BORDO + GRASSETTO)
    fondi = sorted(c.bounds()[1] for c in grezzo); cime = sorted(c.bounds()[3] for c in grezzo)
    caps = cime[len(cime) // 2] - fondi[len(fondi) // 2]
    # spaziatura "a occhio": ogni lettera si avvicina alla precedente finché la distanza vera
    # tra le forme (non tra i rettangoli) è uguale per tutte
    def accosta(gap):
        x, messe = 0.0, []
        for c in grezzo:
            c = c.translate([x + gap - c.bounds()[0], 0])       # parto a distanza gap dal rettangolo della precedente
            if messe:
                prima = messe[-1].offset(gap, R)
                passo = 0.0
                while (prima ^ c.translate([-(passo + 0.05), 0])).area() < 1e-6 and passo < 20:
                    passo += 0.05
                c = c.translate([-passo, 0])
            messe.append(c); x = c.bounds()[2]
        return CrossSection.batch_boolean(messe, OpType.Add)
    g = SPAZIO / 1.5
    for _ in range(3):            # il gap si misura prima della scala: lo aggiusto un paio di volte
        lett = accosta(g)
        sx = T / (lett.bounds()[2] - lett.bounds()[0]); g = SPAZIO / sx
    lett = accosta(g)
    sx = T / (lett.bounds()[2] - lett.bounds()[0])
    sy = (ALTO_TOT - 2 * BORDO_V - 2 * GRASSETTO) / caps
    lett = lett.scale([sx, sy]).offset(GRASSETTO, R)
    # base: il fondo della maggior parte delle lettere. La coda della Q scende molto sotto:
    # la accorcio (come nel logo) e taglio dritto il bordo nero, così la lampada sta in piedi
    fondi = sorted(c.bounds()[1] for c in lett.decompose())
    base = fondi[len(fondi) // 2]
    sopra = lambda y: CrossSection.square([1000, 1000]).translate([-500, y])
    # Q: tolgo la coda originale (scende troppo sotto) e ne metto una diagonale ben visibile,
    # che parte dentro l'occhiello e attraversa l'anello in basso a destra
    pezzi = sorted(lett.decompose(), key=lambda c: c.bounds()[0])
    q = pezzi[0] ^ sopra(base - 0.5)
    bq = q.bounds(); w, h = bq[2] - bq[0], bq[3] - bq[1]; cx, cy = (bq[0] + bq[2]) / 2, (bq[1] + bq[3]) / 2
    tratto = pezzi[2].bounds()[2] - pezzi[2].bounds()[0]          # spessore della I
    r = tratto * CODA_SPESS / 2
    coda = (CrossSection.circle(r).translate([cx + CODA_DA * w, cy - CODA_DA * h]) +
            CrossSection.circle(r).translate([cx + CODA_A * w - r * 0.7, cy - CODA_A * h + r * 0.7])).hull()
    lett = CrossSection.batch_boolean([q, coda] + pezzi[1:], OpType.Add) ^ sopra(base - 1.5)
    sag = lett.offset(BORDO, R) ^ sopra(base - BORDO_V)
    # sagoma piena: un rettangolo dal centro della prima lettera al centro dell'ultima, alto quanto la
    # scritta col bordo; alle due estremità segue il profilo della Q e della Y. Dentro: un unico vano per i LED
    comp = sorted(lett.decompose(), key=lambda c: c.bounds()[0])
    bq, by_, bt = comp[0].bounds(), comp[-1].bounds(), lett.bounds()
    fascia = CrossSection.square([(by_[0] + by_[2]) / 2 - (bq[0] + bq[2]) / 2, bt[3] + BORDO_V - (base - BORDO_V)]) \
        .translate([(bq[0] + bq[2]) / 2, base - BORDO_V])
    # la Y la riempio fino al suo contorno esterno (niente tacca tra i bracci)
    # Q e Y riempite fino al loro contorno esterno (niente buco della Q che passa da parte a parte, niente tacca nella Y)
    sag = (sag + fascia + comp[0].hull().offset(BORDO, R) + comp[-1].hull().offset(BORDO, R)).offset(3, R).offset(-3, R) ^ sopra(base - BORDO_V)
    # sopra dritto: all'altezza delle lettere piatte (Q e C, tonde, salgono di qualche decimo in più)
    cima = sorted(c.bounds()[3] for c in comp)[len(comp) // 2] + BORDO_V
    sag = sag - CrossSection.square([1000, 100]).translate([-500, cima])
    b = sag.bounds(); centro = [-(b[0] + b[2]) / 2, -(b[1] + b[3]) / 2]
    # la faccia a vista è quella sul piatto (z=0): vista da lì la scritta deve leggersi dritta
    lett = lett.translate(centro).mirror([0, 1]); sag = sag.translate(centro).mirror([0, 1])
    vuoto = sag.offset(-PARETE, R)
    sb = sag.bounds()
    print("lampada mm: %.1f × %.1f × %.0f" % (sb[2] - sb[0], sb[3] - sb[1], PROF + RETRO),
          "| pezzi della sagoma:", len(sag.decompose()), "| vano interno in pezzi:", len(vuoto.decompose()))

    # --- guscio (sdraiato, frontale a z=0 in basso = sul piatto)
    guscio = Manifold.extrude(sag, PROF) - Manifold.extrude(vuoto, PROF).translate([0, 0, FRONTALE])
    guscio = guscio - Manifold.extrude(lett.offset(GIOCO, R), FRONTALE + 0.2).translate([0, 0, -0.1])
    # --- lettere: piastra a forma di lettera + bordino dietro (resta dentro il guscio)
    lett_p = Manifold.extrude(lett, LETT) + Manifold.extrude(lett.offset(FL_LARGA, R), FLANGIA).translate([0, 0, LETT])
    # a filo col frontale: la lettera è spessa 1,2, il frontale 2 -> sporge dietro di 0,8 + bordino
    # --- retro: piastra + labbro che entra nel guscio, foro cavo, 2 asole
    retro = Manifold.extrude(sag, RETRO)
    lab = vuoto.offset(-GIOCO, R)
    retro = retro + Manifold.extrude(lab - lab.offset(-1.6, R), LABBRO).translate([0, 0, RETRO])
    # asole: dove dentro il vano c'è posto per tutta l'asola (cerco vicino al 20% e all'80% della lunghezza)
    import numpy as np
    dentro = vuoto.offset(-1.5, R); asole = []
    for f in (0.2, 0.8):
        x0 = sb[0] + (sb[2] - sb[0]) * f
        for dx in np.arange(0, 30, 1.0):
            trovata = None
            for x in (x0 + dx, x0 - dx):
                for y in np.arange(sb[1], sb[3], 1.0):
                    asola = (CrossSection.circle(4.0).translate([x, y]) + CrossSection.circle(2.0).translate([x, y - 7])).hull()   # in piedi la parte stretta va in alto
                    if (asola - dentro).area() < 1e-6:
                        trovata = asola; break
                if trovata: break
            if trovata: break
        assert trovata, "nessun posto per l'asola"
        retro = retro - Manifold.extrude(trovata, RETRO + 1).translate([0, 0, -0.5]); asole.append(trovata)
    # foro per il cavo USB (Ø 7): il primo posto libero partendo dal centro
    for x in sorted(np.arange(sb[0], sb[2], 1.0), key=abs):
        foro = next((CrossSection.circle(3.5).translate([x, y]) for y in np.arange(sb[1], sb[3], 1.0)
                     if (CrossSection.circle(3.5).translate([x, y]) - vuoto.offset(-2.0, R)).area() < 1e-6), None)
        if foro:
            break
    retro = retro - Manifold.extrude(foro, RETRO + 0.2).translate([0, 0, -0.1])
    # Il retro va girato sottosopra per chiudere il guscio: per stamparlo (labbro in su) lo disegno
    # specchiato, così una volta girato combacia. Poi incido il marchio sulla faccia esterna (sul piatto).
    retro = retro.mirror([0, 1, 0])
    buchi = CrossSection.batch_boolean([foro] + asole, OpType.Add).mirror([0, 1])
    # marchio in proporzione alla lampada: circa un quinto della lunghezza, mai più di 2/3 dell'altezza
    larg_logo = min(0.2 * (sb[2] - sb[0]), 0.65 * (sb[3] - sb[1]))
    retro = incidi_marchio(retro, sag.mirror([0, 1]), larg_logo, larg_min=0.6 * larg_logo, prof=0.6, evita=buchi)

    os.makedirs(os.path.join(QUI, "parti"), exist_ok=True); os.makedirs(os.path.join(QUI, "stampa"), exist_ok=True)
    for f in os.listdir(os.path.join(QUI, "parti")):
        os.remove(os.path.join(QUI, "parti", f))
    # montata: frontale verso -y, in piedi
    def in_piedi(m):
        return m.rotate([-90, 0, 0]).translate([0, 0, -sb[1]])
    lett_mont = lett_p.translate([0, 0, FRONTALE - LETT])        # faccia della lettera a filo del frontale
    retro_mont = retro.rotate([180, 0, 0]).translate([0, 0, PROF + RETRO])   # rotazione vera, come la giri a mano
    scena = []
    for nome, m, col in (("guscio", guscio, "nero"), ("lettere", lett_mont, "arancione"), ("retro", retro_mont, "nero")):
        f = os.path.join(QUI, "parti", nome + ".stl"); salva_stl(in_piedi(m), f); scena.append({"stl": f, "colore": COLORI[col]})
    json.dump(scena, open(os.path.join(QUI, "parti", "scena.json"), "w"))
    assert (guscio ^ lett_mont).volume() < 0.05 and (guscio ^ retro_mont).volume() < 0.05 and (lett_mont ^ retro_mont).volume() < 0.05

    c = lambda m: m.translate([-sb[0] + 3, -sb[1] + 3, 0])
    for f in os.listdir(os.path.join(QUI, "stampa")):
        os.remove(os.path.join(QUI, "stampa", f))
    scrivi_3mf(os.path.join(QUI, "stampa", "1_guscio_nero.3mf"), [("guscio", [("guscio", "nero", c(guscio))], (0, 0))])
    scrivi_3mf(os.path.join(QUI, "stampa", "2_lettere_arancioni.3mf"), [("lettere", [("lettere", "arancione", c(lett_p))], (0, 0))])
    scrivi_3mf(os.path.join(QUI, "stampa", "3_retro_nero.3mf"), [("retro", [("retro", "nero", retro.translate([-sb[0] + 3, sb[3] + 3, 0]))], (0, 0))])
    for n, m in (("guscio", guscio), ("lettere", lett_p), ("retro", retro)):
        print(f"{n}: {m.volume() / 1000:.1f} cm³ (~{m.volume() / 1000 * 1.24:.0f} g pieno)")

if __name__ == "__main__":
    main()
