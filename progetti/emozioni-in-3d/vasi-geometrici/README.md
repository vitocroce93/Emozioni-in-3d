# Vasi geometrici – Emozioni in 3D

![Collezione](rendering/collezione.jpg)

Linea di oggetti a facce piatte, tutti disegnati da noi: nessuna licenza di terzi, si possono vendere liberamente. Ogni pezzo è cavo e ha il marchio (**solo il cuore con la V**, senza scritta) **inciso sotto il fondo**: il più grande che il fondo permette (≈46 mm sul vaso, ≈23 mm sul mini), profondo 1 mm, così si legge anche stampato sul piatto ruvido.

## Stili

| Stile | Com'è |
|---|---|
| `origami` | rombi a punta su file sfalsate, come i vasi origami classici |
| `spirale` | poligono a 9 lati che ruota salendo: nastri a spirale |
| `stella` | stella a 8 punte ritorta, costole profonde |
| `cristallo` | poche facce grandi, forma a gemma |
| `origami_spirale` | pieghe origami che girano attorno al vaso |
| `onda` | costole verticali che salgono a zig-zag |
| `nido` | nido d'ape: esagoni in rilievo con la punta in alto, interno liscio |

## Oggetti (per ogni stile)

| Oggetto | Misure circa | PLA circa | Note |
|---|---|---|---|
| `vaso` | Ø 81–91 × 130 mm | 75–133 g (il nido è il più pesante) | |
| `portapenne` | Ø 73–84 × 100 mm | 64–90 g | |
| `portacandela` | Ø 69–77 × 50 mm | 33–46 g | ci sta un lumino Ø 39 mm (controllato su tutti): **usare lumini LED**, il PLA non regge la fiamma |
| `mini` (bomboniera) | Ø 46–53 × 70 mm | 20–31 g | **nome e data incisi** su un pannello a rombo, parete 1,6 mm |
| `fioriera` | Ø 97–121 × 78 mm | 69–113 g | coprivaso per **piantina grassa** in vasetto da vivaio Ø 8,5 cm |
| `fioriera_mini` | Ø 71–83 × 56 mm | 31–54 g | coprivaso per vasetto Ø 5,5 cm, con **nome e data**: la bomboniera con piantina |

### Fioriere per piantine grasse

![Fioriere](rendering/fioriere.jpg)
![Mini con piantina](rendering/fioriere_mini.jpg)

- La piantina resta nel suo **vasetto di plastica del vivaio**: si sfila per annaffiare, poi si rimette. Così il vaso stampato resta asciutto e non servono fori o sottovasi.
- La larghezza di ogni fioriera è calcolata **stile per stile** perché il vasetto (Ø 8,5 × 7,2 cm, oppure Ø 5,5 × 5 cm, a tronco di cono) entri con 1,5 mm di gioco. Il programma lo controlla da solo a ogni quota.
- Prima di stampare in serie, **misura i vasetti del tuo fornitore**. Se sono diversi, cambia `VASETTI` in `genera_vasi.py` e rigenera.
- La piantina dei rendering e del 3D (`pianta.py`) serve solo per le immagini: non si stampa.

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

## Sito: anteprime e 3D

- `render_sito.py`: anteprime bianche su sfondo trasparente, che la pagina colora. Per le fioriere fa due livelli separati, vaso e piantina.
- `esporta_glb.py <cartella>`: modelli 3D leggeri (glTF salvato in .json, perché il sito non serve i .glb) per la vista che si gira col dito. Il materiale `pla` lo colora la pagina, e piantina e terriccio si possono nascondere.

## Rigenerare e inventare nuove forme

```bash
python3 genera_vasi.py                                         # tutto (7 stili x 6 oggetti)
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

## Nome anche sul vaso grande

```bash
python3 genera_vasi.py --oggetti vaso --stili origami,onda --nome "Greta|e Cloè" --data "" --file greta_cloe
```
`|` manda a capo. Su vaso e portapenne pannello e scritta sono 1,6 volte quelli dei mini.
Lo stile **stella** non è adatto: le costole profonde tagliano la scritta.
![Greta e Cloè](rendering/vaso_greta_cloe.jpg)

## Stile Pietra

![set pietra](rendering/set_pietra.jpg)

Come il vetro tagliato a mano: un uovo liscio tagliato da 28 piani messi a caso, che lasciano grandi facce piatte
irregolari. Stesso seme = stessa pietra, quindi un lotto di bomboniere esce tutto uguale.
Senza nome e data: la pietra resta pulita, solo il cuore sotto il fondo.
File: `stampa/mini_pietra.3mf` (bomboniera 7 cm, ~19 g), `vaso_pietra`, `portacandela_pietra`, `portapenne_pietra`.
Rigenerare: `python3 genera_vasi.py --stili pietra --oggetti mini,vaso,portacandela,portapenne --nome "" --data ""`.
Colori consigliati: PLA opaco (matte) grigio fumo, antracite, tortora, salvia.
