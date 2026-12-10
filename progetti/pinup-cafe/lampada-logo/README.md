# Lampada logo PIN-UP Cafe (tondo completo)

Insegna luminosa col logo tondo completo («FOOD · ON · MUSIC · NOW»), grande quanto il piatto della P2S.
**Si accende tutto il logo**: tutti i colori sono spessi 1 mm e fanno passare la luce.
Il contorno nero è a linee dritte e non segue la fascia PIN-UP: gli angoli tra fascia e ottagono sono riempiti di nero.
(Variante con solo il bianco acceso: `python3 genera_lampada_logo.py --solo-bianco`.)

- Logo: **244 × 211 mm** · ingombro con guscio: **250 × 217 × 34 mm**
- Marchio Emozioni in 3D inciso sul retro, in proporzione.

![anteprima](anteprime/confronto.png)

## Pezzi (`stampa/`, tutti senza supporti)

| File | Colore | Note |
|---|---|---|
| `1_frontale_colori.3mf` | bianco + grigio + rosso + blu (AMS) | faccia sul piatto, tutto 1 mm |
| `2_guscio_nero.3mf` | nero | contorno a linee dritte, bordino davanti da 1,5 mm dove appoggia il frontale |
| `3_retro_nero.3mf` | nero | si incastra nel guscio; 2 asole per appenderla, foro Ø7 per il cavo, marchio |

## Montaggio
1. Frontale dentro il guscio, appoggiato sul bordino: qualche goccia di colla a caldo/attak sul bordo.
2. Striscia LED (o LED a power bank) incollata sul fondo del retro, rivolta verso il frontale.
3. Cavo dal foro in basso, retro a incastro nel guscio (se lasco, un punto di colla).

## Stampa
- Frontale: bianco **puro** (Jade White) per far passare la luce in modo uniforme.
- Filamenti mancanti: blu scuro e grigio → da comprare (es. PLA Matte Dark Blue, PLA Basic Gray),
  oppure ricolorare in Bambu Studio (es. grigio → nero).

Rigenerare: `python3 genera_lampada_logo.py [--lungo 244] [--solo-bianco]`
