# Bomboniere per il primo compleanno – Emozioni in 3D

![Proposta](rendering/proposta_martina.jpg)

Cinque idee, tutte disegnate da noi. Il carattere delle scritte è **Fredoka** (licenza SIL OFL, si può usare anche per la vendita: `font/OFL.txt`).

| # | Oggetto | Misure circa | Pezzi da stampare | Colori (AMS) |
|---|---|---|---|---|
| 1 | Tortina portaconfetti | Ø 62 × 63 mm (chiusa) | base, coperchio | rosa, bianco, lilla, giallo |
| 2 | Cubetto dei giochi | 46 × 46 × 47 mm | base, coperchio | bianco, rosa, lilla, giallo |
| 3 | Orsetto portaconfetti | 54 × 51 × 79 mm (11 cm col palloncino) | corpo, testa, palloncino | rosa, bianco, nero, giallo |
| 4 | Palloncino calamita | 46 × 74 × 4 mm | uno | rosa, bianco (cambio colore a strato) |
| 5 | Mini vasetto con piantina | Ø 72–81 × 56 mm | uno | un colore (scritta incisa) |

I file sono in `stampa/` (`torta.3mf`, `cubo.3mf`, `orsetto.3mf`, `calamita.3mf`, `vasetto_origami.3mf`, `vasetto_nido.3mf`). Nei 3MF i pezzi sono già girati nel verso di stampa, uno accanto all'altro. Ogni colore è una parte a sé: in Bambu Studio basta associare la parte al filamento giusto.

## Come si chiudono

- **Tortina, cubetto, orsetto**: sul bordo della base sale un collarino di 3 mm. Sotto il coperchio c'è una scanalatura con 0,25 mm di gioco per lato, quindi il coperchio si appoggia e resta fermo. Se è troppo duro o troppo lento, cambia `GIOCO` in `genera.py`.
- **Orsetto**: il palloncino si stampa in piano, poi il bastoncino si infila nella fessura inclinata della zampa. Se serve, si ferma con una goccia di colla.
- **Calamita**: dietro c'è il posto per un magnete al neodimio Ø 10 × 2 mm, da incollare.

## Stampa

- In piedi, strato 0,2 mm, **senza supporti**. Il mento dell'orsetto è inclinato a 45° apposta, e le gocce di glassa e le scritte sporgono solo 0,8 mm.
- I confetti vanno in un sacchettino di tulle o cellophane: il PLA stampato non è adatto al contatto diretto con il cibo.
- Le parti con più colori sprecano un po' di filamento a ogni cambio. La calamita cambia colore una volta sola, quindi conviene stamparne tante insieme.

## Rigenerare con un altro nome

```bash
python3 genera.py --nome "Martina"                         # tutti e quattro
python3 genera.py --nome "Martina" --oggetti calamita --data "14 · 03 · 2027"
python3 sketch_vasetto.py origami "Martina" "1° compleanno"
blender -b -P render.py -- rendering/torta.png parti/torta_scena.json 96 tre_quarti 18
python3 crea_proposta.py "Martina"
```

I pezzi non sono ancora stati provati in stampa: conviene farne uno di prova per ogni modello prima della serie.
