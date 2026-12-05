# Vasi geometrici – Emozioni in 3D

![Collezione](rendering/collezione.jpg)

Linea di oggetti a facce piatte, tutti disegnati da noi: nessuna licenza di terzi, si possono vendere liberamente. Ogni pezzo è cavo e ha il logo **Emozioni in 3D inciso sotto il fondo**.

## Stili

| Stile | Com'è |
|---|---|
| `origami` | rombi a punta su file sfalsate, come i vasi origami classici |
| `spirale` | poligono a 9 lati che ruota salendo: nastri a spirale |
| `stella` | stella a 8 punte ritorta, costole profonde |
| `cristallo` | poche facce grandi, forma a gemma |
| `origami_spirale` | pieghe origami che girano attorno al vaso |
| `onda` | costole verticali che salgono a zig-zag |
| `nido` | nido d'ape: esagoni in rilievo con la punta in alto |

## Oggetti (per ogni stile)

| Oggetto | Misure circa | PLA circa | Note |
|---|---|---|---|
| `vaso` | Ø 82–91 × 130 mm | 75–103 g | |
| `portapenne` | Ø 73–84 × 100 mm | 64–73 g | |
| `portacandela` | Ø 69–77 × 50 mm | 33–39 g | ci sta un lumino Ø 39 mm (controllato su tutti): **usare lumini LED**, il PLA non regge la fiamma |
| `mini` (bomboniera) | Ø 46–53 × 70 mm | 20–28 g | **nome e data incisi** su un pannello a rombo, parete 1,6 mm |

![Set coordinati](rendering/set_origami.jpg)
![Mini bomboniere](rendering/mini_tutti.jpg)

I file sono `stampa/<oggetto>_<stile>.3mf`, per esempio `stampa/mini_nido.3mf`. I mini di esempio portano "Giulia – 12 · 05 · 2027".

## Personalizzare i mini

```bash
python3 genera_vasi.py --oggetti mini --stili nido,onda --nome "Marco" --data "08 · 06 · 2027"
```

Il nome si adatta da solo al pannello: con nomi lunghi diventa più piccolo. Per due nomi, per esempio un matrimonio, usa `--nome "Anna & Luca"`.

## Stampa

- In piedi, strato 0,2 mm, 3 perimetri, riempimento 10–15%, **senza supporti**. Nessuna faccia pende più di circa 30°, e le pareti dei pannelli e degli esagoni sono inclinate a 45°.
- Il logo sotto il fondo si stampa direttamente sul piatto.
- **Modalità vaso (Spiral vase)**: solo per vasi e portapenne senza nome. In Bambu Studio viene una parete singola: leggerissima, ma più fragile.
- Vanno bene il PLA Matte pastello, il bianco e il PLA Silk.
- Non sono stagni garantiti: per i fiori freschi metti dentro una provetta o un bicchiere.

## Rigenerare e inventare nuove forme

```bash
python3 genera_vasi.py                                         # tutto (7 stili x 4 oggetti)
python3 genera_vasi.py --stili spirale --oggetti vaso          # un pezzo solo
blender -b -P render.py -- out.png 48 "#A9C3B0" tre_quarti vaso_spirale 0
blender -b -P render.py -- out.png 48 "#A9C3B0" tre_quarti portacandela_spirale,vaso_spirale,portapenne_spirale 0 1.35
```

In `genera_vasi.py` ogni stile è una piccola funzione che, per ogni anello di punti, dice di quanto ruota e quanto è largo. Si possono variare:

- `M`, le facce per giro;
- `N`, le file;
- il profilo, cioè quanto è bombato;
- la torsione;
- le pieghe dentro/fuori.

Le misure di ogni oggetto sono nella tabella `OGGETTI`.
