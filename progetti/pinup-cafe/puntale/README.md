# Puntale PIN-UP Cafe – medaglione da 18 cm per la punta curva

![Puntale](rendering/puntale_tavola.jpg)

Medaglione Ø 180 mm, spesso 12 mm, con il logo tondo a colori su **entrambe le facce**, appeso alla punta con una **catenella stampata** di 4 anelli.

## File (`stampa/`)

| File | Cosa | Colori AMS |
|---|---|---|
| `medaglione_fronte.3mf` | metà con i **fori** per i perni | bianco, grigio, rosso, blu |
| `medaglione_retro.3mf` | metà con i **4 perni** | bianco, grigio, rosso, blu |
| `catenella.3mf` | 4 anelli già concatenati (71 mm) | uno a scelta (grigio nei rendering) |

## Stampa

- **Metà del medaglione:** già orientate, con la **faccia del logo sul piatto** (il logo è stampato nei primi 3 strati, a filo, quindi la superficie viene liscia e lucida sul piatto liscio). Assegna le 4 parti agli slot bianco, grigio, rosso e blu. Qui i cambi colore sono nello stesso strato: per un pezzo unico va bene.
- **Riempimento:** 8–10% (gyroid), 2 perimetri, 4 strati sotto e 3 sopra. Peso stimato del medaglione intero: **~120–140 g**; Bambu Studio darà il valore esatto. Se pesa troppo per la punta, abbassa il riempimento o rigenera a 15 cm (`DIAMETRO`).
- **Catenella:** si stampa così com'è, senza supporti: gli anelli sono inclinati a 45° e già agganciati tra loro. Togli la catenella dal piatto con delicatezza.
- La scritta "FOOD · ON · MUSIC · ROW" a questa misura è alta circa 5 mm: è stampabile senza problemi.

## Montaggio

1. Appoggia la metà **retro** con i perni verso l'alto.
2. Metti **l'ultimo anello** della catenella nella **scanalatura** in cima all'occhiello.
3. Chiudi con la metà **fronte**: i perni entrano a pressione (gioco 0,1 mm per lato). Per un montaggio definitivo metti una goccia di colla sui perni.
4. L'anello resta chiuso dentro l'occhiello; il primo anello in alto si aggancia alla punta dell'albero (con un filo di ferro o una fascetta, se la punta è liscia).

Controlli fatti sul modello: gli anelli della catenella non si toccano e sono agganciati; i perni entrano nei fori senza interferenze; l'anello nell'occhiello non tocca le due metà ma non può uscire.

## Rigenerare

```bash
python3 genera_puntale.py                                   # parti/ e stampa/
blender -b -P render_puntale.py -- albero out.png 96        # albero | fronte | retro | esploso
```
