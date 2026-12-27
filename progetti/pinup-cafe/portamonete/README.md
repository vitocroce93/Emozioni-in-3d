# Portamonete da banco PIN-UP

![anteprima](anteprime/portamonete.jpg)

Sei canali, uno per moneta: **2 €, 1 €, 50, 20, 10, 5 cent**. Le monete stanno in piedi, in fila come in un
rotolino; ogni canale è largo quanto la sua moneta (+1,6 mm) e profondo in modo che ogni moneta sporga di circa 8 mm.
Davanti, a filo, il valore di ogni canale nel secondo colore. Sotto, il cuore Emozioni in 3D.

- Ingombro 163 × 201 × 20 mm (entra nel piatto della P2S)
- Canali lunghi 18 cm: circa 80 monete da 2 €, 77 da 1 €, 75 da 50 c, 84 da 20 c, 93 da 10 c, 107 da 5 c
- `stampa/portamonete.3mf`: corpo + scritte (due colori, AMS). Circa 180 g con 4 pareti e riempimento 15%
- Stampa: com'è, fondo sul piatto, niente supporti; strato 0,2 mm

Rigenerare: `python3 genera_portamonete.py [--lungo 180] [--colore nero] [--scritte bianco]`

# Portamonete tondo per le consegne

![anteprima](anteprime/portamonete_tondo.jpg)

Da tenere in una mano. Sei tubi verticali in cerchio (2 € davanti, poi in senso orario 1 €, 50, 20, 10, 5 cent):
- **si caricano da sopra** (imbocco svasato);
- **escono sotto**: col pollice nella tacca del fondo si spinge la moneta di sotto verso l'esterno; la **fessura** nella
  parete è alta lo spessore di quella moneta + 0,55 mm, quindi ne esce **una sola** alla volta;
- il valore è scritto sopra ogni fessura (secondo colore, a filo); il vuoto centrale è aperto sotto e chiuso sopra.

- Ø 87 × 95 mm, circa 190 g di PLA (4 pareti, 15%)
- Capienza: ~42 da 2 €, 39 da 1 €, 38 da 50 c, 43 da 20 c, 47 da 10 c, 55 da 5 c (circa 158 €)
- `stampa/portamonete_tondo.3mf` (rosso + scritte bianche). In piedi, fondo sul piatto, niente supporti
  (la fessura e l'imbocco sono ponti corti). Strato 0,2 mm.

Rigenerare: `python3 genera_dispenser.py [--alto 95] [--colore rosso] [--scritte bianco]`

# Portamonete con SumUp Solo

![anteprima](anteprime/portamonete_sumup.jpg)

Blocco rettangolare 89 × 94 × 75 mm. Al centro la **tasca per il SumUp Solo** in piedi: si infila da sopra e si
appoggia su un **fermo** a 20 mm dal fondo, così sporge 28 mm e si prende con due dita; ai lati corti due **tacche
per le dita**. Davanti 3 tubi (2 €, 1 €, 50 c), dietro 3 tubi (20, 10, 5 c), che funzionano come nel portamonete
tondo: carico da sopra, una moneta alla volta da sotto col pollice. I valori sono scritti sul piano di sopra, accanto a ogni tubo: il cambio colore serve solo negli ultimi 3 strati.

- Tasca 84,4 × 19,0 mm per un SumUp di 83 × 83 × 17,6 mm (misure del manuale, **da verificare col calibro**)
- Capienza ~122 €: 32 da 2 €, 31 da 1 €, 30 da 50 c, 33 da 20 c, 37 da 10 c, 43 da 5 c
- Circa 220 g di PLA; `stampa/portamonete_sumup.3mf` (rosso + scritte bianche), in piedi, senza supporti

Rigenerare: `python3 genera_portamonete_sumup.py --sumup 83x83x17.6 [--gioco 0.7] [--alto 75] [--sporge 28]`
