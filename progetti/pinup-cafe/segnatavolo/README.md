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
