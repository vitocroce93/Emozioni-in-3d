# Emozioni in 3D – Bomboniere Comunione e Cresima

![Linea](rendering/gruppo.jpg)

Sei modelli personalizzabili (nome, data, evento, colore del rilievo), circa 6 cm, con foro per il nastrino.

| Modello | Tipo | Eventi | Misure |
|---|---|---|---|
| Colomba con ulivo | religioso | Comunione, Cresima | 66 × 77 × 4,4 mm |
| Calice con ostia | religioso | Comunione | 54 × 90 × 4,4 mm |
| Croce con aureola | religioso | Comunione, Cresima | 54 × 80 × 4,4 mm |
| Albero della vita | non religioso | Comunione, Cresima | 60 × 66 × 4,4 mm |
| Cuore | non religioso | Comunione, Cresima | 54 × 55 × 4,4 mm |
| Fiore | non religioso | Comunione, Cresima | 56 × 62 × 4,4 mm |

**Stampa:** base bianca 0–3,2 mm, rilievo colorato 3,2–4,4 mm (decorazioni + testi): un colore per strato, un solo cambio filamento. Strato 0,2 mm.

## Generare il 3MF di un ordine

```bash
python3 genera.py --modello cuore --nome Aurora --data 16.05.2027 --evento "Prima Comunione" --colore rosa
# -> stampa/cuore_Aurora.3mf
python3 genera.py --tutti        # esempi di tutti i modelli + sito/modelli.json per il configuratore
blender -b -P render.py -- cuore out.png 64 "#C9A24A"   # rendering prodotto (o 'gruppo')
```

Colori disponibili: oro, argento, rosa, azzurro, lilla. Font: Liberation Serif grassetto corsivo per il nome (equivalente a Times New Roman), Liberation Sans grassetto per evento e data; il sito usa Tinos e Arimo, che hanno le stesse misure, così l'anteprima corrisponde alla stampa.

## Prototipo del sito (`sito/`)

`index.html` + `modelli.json` + `img/`: catalogo filtrabile (Comunione/Cresima, religiose/non), configuratore con anteprima dal vivo (stesse forme dei file di stampa), carrello di prova, come funziona, chi siamo, FAQ, richiesta preventivo. Prezzi ed email sono di esempio. Il negozio vero andrà su Shopify.
