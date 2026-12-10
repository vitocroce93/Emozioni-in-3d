# Segnatavolo PIN-UP Cafe con QR del menù

![Segnatavolo](anteprime/tre_quarti.png)

Il QR porta al menù online (`https://claude.ai/artifact/SJSsMWBiregUW4EL1jYw1n`). L'ho controllato leggendolo dalle immagini 3D: funziona anche quando l'immagine è piccola.

## Pezzi (`stampa/segnatavolo.3mf`)

| Pezzo | Misure | Colori |
|---|---|---|
| **Targa** | 90 × 135 × 3,2 mm | bianco + nero (QR) + blu (logo e scritte) + grigio (righe del logo): i 4 slot dell'AMS |
| **Base** | 100 × 38 × 14 mm | blu |

- La targa si stampa **sdraiata, con la faccia in su**. I colori sono intarsiati negli ultimi 0,6 mm, quindi i cambi colore si fanno solo negli ultimi 3 strati e la superficie resta liscia.
- La base ha una fessura profonda 9 mm, inclinata di 10° all'indietro, con 0,2 mm di gioco per lato. Se la targa entra troppo dura o balla, cambia `GIOCO`.
- Strato 0,2 mm, nessun supporto.
- QR: versione 4, 33 × 33 quadretti da 1,8 mm, correzione d'errore M. Con l'ugello da 0,4 si stampa pulito.

## Rigenerare

```bash
python3 genera_segnatavolo.py                                   # menù
python3 genera_segnatavolo.py --url "https://..." --titolo "WI-FI" --sotto "inquadra per collegarti"
```

Se il link del menù cambia, va rigenerato e ristampato. Prima di farne tanti, conviene stamparne uno e provarlo con 2 o 3 telefoni diversi.

# Targhette da tavolo numerate

![Targhette](anteprime/targhette.png)

Targhette piatte da attaccare al tavolo, come quelle di metallo: logo PIN-UP sopra, QR del menù, «MENÙ» in verticale e «TAVOLO n» sotto.

- **Misure**: 74 × 100 × 2,4 mm, angoli arrotondati e bordo superiore smussato.
- **Montaggio**: si attaccano con biadesivo forte (tipo 3M VHB).
- **Stampa**: faccia in su. I colori sono intarsiati negli ultimi 3 strati, quindi la superficie è liscia e si pulisce con un panno.
- **Due versioni**:
  - `bianco`: fondo bianco, QR nero, logo e scritte blu e grigio;
  - `argento`: fondo grigio chiaro e tutto il resto nero, simile alla targhetta di metallo.
- **Uscita**: 6 targhette per piatto, un file `.3mf` per piatto.

```bash
python3 genera_targhette.py --numeri "1,2,2 BIS,3,3 BIS,...,18,18 BIS,19-26,36"   # quelle del locale (44, in stampa/)
python3 genera_targhette.py --tavoli 12                    # tavoli 1–12, fondo bianco
python3 genera_targhette.py --tavoli 20 --fondo argento
python3 genera_targhette.py --numeri 1-8,10,12,DEHORS1      # numeri o nomi a scelta
```
