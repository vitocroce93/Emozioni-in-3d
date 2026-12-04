# Cuore a vaso con texture cubica – Emozioni in 3D

![Cuore a vaso](rendering/cuore_vaso_tavola.jpg)

Cuore in piedi, bombato davanti e dietro, rivestito di cubetti (texture "a pixel"), cavo, con bocca ovale nell'incavo tra i due lobi e fondo piatto. Sul davanti una zona liscia con il logo **Emozioni in 3D inciso in rientranza** (0,9 mm).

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
blender -b -P render.py -- out.png 96 "#E7A9B5" tre_quarti     # fronte | tre_quarti | alto
```
