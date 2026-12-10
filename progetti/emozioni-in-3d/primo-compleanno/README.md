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

## Versione a incastro (un colore per pezzo)

Per la tortina e il cubetto c'è anche la versione a pezzi (`genera_pezzi.py`): ogni pezzo è di un solo colore. Così si stampa la serie **un colore alla volta**, senza cambi dell'AMS e senza spreco, poi si monta a pressione (con una goccia di colla se serve).

![Tortina a pezzi](rendering/torta_pezzi_stampa.jpg)
![Cubetto a pezzi](rendering/cubo_pezzi_stampa.jpg)

| Pezzo | Colore | Come va |
|---|---|---|
| Tortina: base | rosa | ha le sedi della glassa e del nome, profonde 1,2 mm |
| Tortina: glassa | bianco | si stampa capovolta (fascia sul piatto) e si fa scendere dall'alto: le gocce entrano nelle loro sedi |
| Tortina: nome | bianco | targhetta curva a forma di scritta, si stampa in piedi e si preme nella sede |
| Tortina: coperchio | bianco | ha 10 perni e una fessura |
| Tortina: ciuffi di panna (×10) | rosa | hanno un foro sotto e si infilano sui perni |
| Tortina: candelina "1" | lilla | si stampa piatta e il tenone va nella fessura |
| Cubetto: scheletro e coperchio | bianco | sulle facce e sul coperchio ci sono le sedi a forma di disegno |
| Cubetto: M, cuore, nome | rosa | si stampano piatti e si premono nelle sedi |
| Cubetto: stella, cuoricino | lilla | come sopra |
| Cubetto: 1 | giallo | come sopra |

Il gioco degli intarsi è 0,12 mm per lato (`INC` in `genera_pezzi.py`). Se entrano troppo duri o troppo lenti, si cambia lì e si rigenera.

```bash
python3 genera_pezzi.py --nome "Martina"              # stampa/<oggetto>_<colore>.3mf, per una bomboniera
python3 genera_pezzi.py --nome "Martina" --copie 20   # tutti i pezzi per 20 bomboniere
```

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

## Altre età e versione bimbo

Tutti e due gli script accettano `--numero` (età da 1 a 5) e `--iniziale` (la lettera sul cubetto, di base la prima lettera del nome):

```bash
python3 genera.py --nome "Leo" --numero 3
python3 genera_pezzi.py --nome "Tommaso" --numero 2 --iniziale T
```

Per il bimbo cambiano solo i filamenti: azzurro al posto del rosa e verde menta al posto del lilla. Il modello è lo stesso.

## Sezione «Compleanno» del sito

`sito_compleanno.py` prepara le immagini per il configuratore del sito: 4 modelli × età 1–5 × bimba/bimbo, senza nome. Il nome lo scrive la pagina sopra la foto, con lo stesso font della stampa. Le posizioni per la scritta finiscono in `ancore.json`.

```bash
python3 sito_compleanno.py --campioni 64 --paralleli 4   # → ../bomboniere-comunione-cresima/sito/img/compleanno/
```

I pezzi non sono ancora stati provati in stampa: conviene farne uno di prova per ogni modello prima della serie.
