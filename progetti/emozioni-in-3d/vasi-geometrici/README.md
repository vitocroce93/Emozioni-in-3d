# Vasi geometrici – Emozioni in 3D

![Collezione](rendering/collezione.jpg)

Linea di vasi a facce piatte, tutti disegnati da noi (nessuna licenza di terzi). Ogni vaso è cavo con parete di 2 mm e fondo di 2,4 mm, e ha il logo **Emozioni in 3D inciso sotto il fondo**.

| Modello | Stile | Misure | PLA circa |
|---|---|---|---|
| `origami` | rombi a punta su file sfalsate, come i vasi origami classici | 90 × 92 × 130 mm | 91 g |
| `spirale` | poligono a 9 lati che ruota salendo: nastri a spirale | 84 × 84 × 130 mm | 82 g |
| `stella` | stella a 8 punte ritorta, costole profonde | 88 × 88 × 120 mm | 88 g |
| `cristallo` | poche facce grandi, forma a gemma / lanterna | 90 × 90 × 115 mm | 74 g |
| `origami_spirale` | pieghe origami che girano attorno al vaso | 86 × 86 × 135 mm | 86 g |

File pronti: `stampa/vaso_<modello>.3mf`. Il vaso a cuore geometrico è in `../cuore-vaso/`.

## Stampa

- In piedi, strato 0,2 mm, 3 perimetri, riempimento 10–15%, **senza supporti**: nessuna faccia pende più di circa 30°.
- Il logo sotto il fondo esce bene sul piatto texturizzato o liscio. Il primo strato sopra le lettere fa un piccolo ponte.
- **Modalità vaso (spirale)**: se vuoi un vaso leggerissimo e senza cuciture, puoi stampare questi file in "Spiral vase" in Bambu Studio. Viene una parete singola da ~0,45 mm: più fragile, ma usa un terzo del filamento.
- Vanno bene il PLA Matte nei colori pastello, il bianco e il PLA Silk.
- Non sono stagni garantiti: per i fiori freschi metti dentro una provetta o un bicchiere.

## Rigenerare e inventare nuove forme

```bash
python3 genera_vasi.py                 # tutti
python3 genera_vasi.py spirale         # uno solo
blender -b -P render.py -- out.png 48 "#A9C3B0" tre_quarti spirale 0
```

In `genera_vasi.py` ogni modello è una piccola funzione che, per ogni anello, dice di quanto ruota e quanto è largo. Si possono variare:

- `M`, il numero di facce per giro;
- `N`, il numero di file;
- l'altezza e il raggio;
- il profilo (`bombato`);
- la torsione e le pieghe dentro/fuori.
