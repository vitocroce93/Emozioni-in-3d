# Vaso geometrico a cuore (stile origami) – Emozioni in 3D

![Vaso geometrico, versione salvia](rendering/cuore_geometrico_salvia.jpg)
![Lato con il logo](rendering/cuore_geometrico_bianco_logo.jpg)
![Dall'alto](rendering/cuore_geometrico_alto.jpg)
![Versione rosa](rendering/cuore_geometrico_rosa.jpg)

Vaso che **visto dall'alto è un cuore**. Le pareti sono fatte di triangoli piatti, come nei vasi geometrici "origami": 8 file di triangoli, ogni fila sfalsata di mezzo passo e alternativamente in fuori e in dentro, così si formano le pieghe a zig-zag. Sul fianco di un lobo c'è un **pannello a rombo incassato** con il marchio (cuore con la V) **inciso** (0,9 mm).

- Misure: **circa 107 × 94 × 92 mm**; parete 2,2 mm; fondo 2,6 mm; bocca aperta a cuore.
- File: `stampa/cuore_geometrico.3mf` (un colore).

## Stampa

- In piedi sul fondo, strato 0,2 mm, 3 perimetri, riempimento 10–15%. **Nessun supporto**: le pieghe pendono al massimo di circa 30° e le pareti del pannello sono inclinate a 45°.
- I colori pastello opachi (PLA Matte) e il bianco fanno risaltare le pieghe.
- Il fondo all'interno non è stagno: per i fiori freschi usa una provetta o un bicchierino dentro, oppure fiori secchi o finti.

## Rigenerare

```bash
python3 cuore_geometrico.py [--larghezza 100] [--altezza 92] [--anelli 8] [--punti 18] [--piega 0.12] [--logo 28]
blender -b -P render.py -- out.png 64 "#A9C3B0" tre_quarti cuore_geometrico -150
```

- `--anelli`: quante file di triangoli in altezza;
- `--punti`: quanti triangoli per giro (meno = facce più grandi);
- `--piega`: quanto sporgono le pieghe (0,08 morbido, 0,15 molto marcato);
- `--logo`: larghezza del logo in mm.

---

# Cuore a vaso con texture cubica – Emozioni in 3D

![Cuore a vaso](rendering/cuore_vaso_tavola.jpg)

Cuore in piedi, bombato davanti e dietro, rivestito di cubetti (texture "a pixel"), cavo, con bocca ovale nell'incavo tra i due lobi e fondo piatto. Sul davanti una zona liscia con il marchio (cuore con la V) **inciso in rientranza** (0,9 mm).

- Misure: **95 × 62 × 80 mm**; bocca 28 × 15 mm; parete 2,2 mm; fondo 2,4 mm.
- Cubetti da 3,4 mm (dimensioni leggermente variabili, su griglia).
- File: `stampa/cuore_vaso.3mf` (un colore).

## Stampa

- In piedi sul fondo piatto, strato 0,2 mm, 3 perimetri, riempimento 10–15%.
- Prova **senza supporti**: i fianchi del cuore scendono a circa 45° e i cubetti sporgono al massimo ~1,7 mm. Se la parte bassa sbava, attiva i supporti ad albero "solo dal piatto".
- Dentro, la cima dei lobi è una cupola: le ultime file si chiudono in piccolo, di solito senza problemi.
- È in PLA: per acqua e fiori freschi meglio inserire una provetta di vetro, oppure usarlo con fiori secchi o finti.

## Rigenerare

```bash
python3 genera_cuore_vaso.py [--larghezza 92] [--profondita 62] [--cubo 3.4] [--parete 2.2]
blender -b -P render.py -- out.png 96 "#E7A9B5" tre_quarti     # fronte | tre_quarti | alto  [stl] [rotazione z]
```
