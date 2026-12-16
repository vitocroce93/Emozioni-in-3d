# Gadget compleanni – Emozioni in 3D per PIN-UP Cafe

Tutti i gadget hanno il marchio **Emozioni in 3D** (solo il cuore con la V, senza scritta) inciso sotto (`../../../loghi/emozioni_in_3d_*`, modulo `strumenti/marchio.py`).

## Hamburger antistress a fette scorrevoli

![Chiuso, allungato e da sotto](rendering/antistress_tavola.jpg)

Hamburger (Ø 66 × 54 mm) tagliato in **8 fette inclinate a 45°**. Ogni fetta ha sotto un **perno a fungo** che sta in una **guida** della fetta inferiore:

- il fungo **scorre** lungo la guida (fino a 13 mm per fetta): tirando, l'hamburger diventa una torre lunga;
- il fungo **ruota** su se stesso: la torre si attorciglia;
- la testa del fungo è più larga del collo della guida, quindi le fette **non si staccano mai**; spingendo, torna un hamburger.

Meccanismo progettato da zero (non è il file di MakerWorld).

## Stampa (`stampa/hamburger_antistress.3mf`)

- **Un pezzo unico, già montato** (print-in-place), in piedi, **senza supporti**: tutte le superfici rivolte verso il basso sono a 45°.
- **Colori a strati** (un colore per strato, 4 slot AMS): pane 0–12 mm → carne 12–21 → insalata 21–25 → pomodoro 25–28,6 → pane 28,6–54. Sotto: marchio (cuore con la V) inciso.
- Gioco tra le fette 0,4 mm, tra fungo e guida 0,35 mm.
- Strato 0,2 mm (non di più, per non saldare le fette), 2 perimetri, riempimento 10–15%.
- Appena stampato: **muovi subito tutte le fette** una per una, per staccare eventuali filamenti tra una fetta e l'altra.
- Bambu Studio potrebbe segnalare qualche spigolo "da riparare" (punti in cui due superfici si toccano in una linea): si ripara da solo, non cambia nulla.

**Controlli fatti sul modello:** le fette non si toccano né da chiuse né tutte allungate e attorcigliate; tirando una fetta il fungo la trattiene; nessun colore sospeso nel vuoto; niente sotto il piano di stampa.

Consumo stimato: 70–100 g, 3–5 ore (il valore esatto lo dà Bambu Studio). Per un gadget più veloce si può rimpicciolire.

## Pesciolino e polpo snodati (flexi)

![Snodati](rendering/snodati_tavola.jpg)

| File | Misure | Segmenti | Colori (cambio a quota) |
|---|---|---|---|
| `stampa/pesciolino_snodato.3mf` | 114 × 38 × 9,8 mm | testa + 4 segmenti + coda | azzurro 0–8 mm → bianco 8–9 → nero 9–9,8 |
| `stampa/polpo_snodato.3mf` | Ø 97 × 9,8 mm | testa + 8 tentacoli × 3 segmenti | arancio 0–8 mm → bianco 8–9 → nero 9–9,8 |

- **Un pezzo unico già snodato**, piatto sul piatto, senza supporti. Logo Emozioni in 3D inciso sotto la testa.
- **Snodo:** testa tonda bombata nel segmento "figlio", sede con feritoia a ventaglio nel "padre"; ogni snodo ruota di ±28°; la testa non esce né di lato né in verticale; il bordo tra i segmenti è un arco centrato sullo snodo, con due tacche a V che lasciano spazio alla rotazione.
- Gioco 0,35 mm. Strato 0,2 mm, 2–3 perimetri, riempimento 15%. Appena stampati, piegali in tutte le direzioni per staccare gli snodi.

**Controlli fatti sul modello:** nessuna compenetrazione da dritti e con ogni snodo piegato a ±27°; tirando un segmento di 1,2 mm in fuori o di 1,4 mm in su la testa dello snodo tocca la sede (non si sfila); colori tutti appoggiati.

## Portachiavi polpo con tentacoli a perline

![Portachiavi polpo](rendering/portachiavi_polpo.jpg)

Testa tonda Ø 27 mm con anellino, occhioni a parte, 8 tentacoli da 3 perline che penzolano. Altezza ~61 mm (con il supporto).

| File | Cosa | Colori |
|---|---|---|
| `stampa/portachiavi_polpo.3mf` | polpo intero, già montato | un colore (giallo, viola, verde acqua…) |
| `stampa/portachiavi_polpo_occhi.3mf` | 2 occhi | bianco, poi nero per la pupilla (cambio a 3,0 mm) |

- **In piedi, senza supporti di Bambu Studio**: le perline si stampano una sopra l'altra; ognuna ha sotto un **perno a rombo** (due coni a 45°) chiuso nella camera della perlina sotto, più largo del foro: dondola e sale/scende ma non si stacca.
- La testa è sferica fino a 45° sotto l'equatore e poi a cono: tutte le sporgenze sono a 45°.
- **Colonnina centrale = supporto da staccare**: regge la testa durante la stampa. Dopo la stampa si spezza con le dita nel collo sottile (Ø 1,8 mm) sotto la testa.
- Gioco 0,4 mm. Strato 0,2 mm (non di più), appena stampato muovi tutti i tentacoli.
- **Occhi**: si infilano a pressione nei due fori della testa (perno Ø 3,0 in foro Ø 3,2: con una goccia di colla restano fissi).

Controlli sul modello: nessuna compenetrazione tra i 25 pezzi; tirando una perlina il perno la trattiene; c'è gioco per dondolare.

## Serpente, drago, hot dog snodati e patatine ciondolo

![Nuovi gadget](rendering/nuovi_gadget_tavola.jpg)

| File | Misure | Colori (un colore per strato) | Note |
|---|---|---|---|
| `stampa/serpente_snodato.3mf` | 188 × 23 × 9,8 mm | corpo 0–8 mm → bianco 8–9 → nero 9–9,8 | 14 snodi ±28°; marchio (cuore con la V) sotto la testa; colore del corpo a piacere |
| `stampa/drago_snodato.3mf` | ~190 × 80 × 9,8 mm | corpo → bianco (occhi, venature ali) → nero | 9 snodi ±28°; corna e ali sulla parte davanti; logo sotto |
| `stampa/hotdog_snodato.3mf` | 110 × 30 × 8,8 mm | pane 0–5 → wurstel 5–8 → senape 8–8,8 | linea PIN-UP; 7 snodi ±15°; logo PIN-UP inciso sotto. Sopra ogni snodo il wurstel fa un piccolo **ponte** (~6 mm) che le Bambu stampano senza supporti |
| `stampa/patatine_ciondolo.3mf` | 27 × 15 × 47 mm | rosso 0–22 → bianco 22–27 → giallo 27–47 | linea PIN-UP; stemma tondo PIN-UP inciso sul davanti; anellino per il portachiavi |

Controlli: serpente, drago e hot dog senza compenetrazioni da dritti e piegati, snodi che trattengono; colori appoggiati (tranne i ponti voluti dell'hot dog).

## Versioni TONDE: serpente, hot dog, calamaro

![Tondi](rendering/tondi_tavola.jpg)

| File | Misure | Colori | Note |
|---|---|---|---|
| `stampa/serpente_tondo.3mf` + `serpente_tondo_occhi.3mf` | 201 × 26 × 14,5 mm | corpo a piacere; occhi bianco + pupilla nera | testa triangolare bombata, corpo a tubo affusolato, coda a punta; 12 snodi ±28°; marchio (cuore con la V) sotto la testa |
| `stampa/hotdog_tondo.3mf` | 103 × 26 × 18,8 mm | pane 0–8 → wurstel 8–18 → senape 18–18,8 | linea PIN-UP; wurstel tondo sul panino tondo; 7 snodi ±10°; logo PIN-UP inciso sotto |
| `stampa/calamaro.3mf` + `calamaro_occhi.3mf` | 29 × 31 × 87 mm | corpo a piacere; occhi bianco + nero | mantello a punta con pinne, anellino in cima, 10 tentacoli da 4 perline (2 con la paletta); colonnina centrale da staccare |

- **Come fa a essere tondo e stampabile:** ogni segmento è "scolpito" da un tubo con sezione a goccia (base piatta stretta, fianchi a 45°, cupola sopra). Gli snodi stanno nella parte bassa (0–7 mm nel serpente, 0–8 nell'hot dog); sopra, il segmento precedente fa da **tetto** sopra la testa dello snodo (piccolo ponte di ~5–6 mm).
- **Occhi a parte:** si infilano a pressione nei fori (perno Ø 3,0 in foro Ø 3,2), così il corpo resta di un colore per strato.
- Controlli: nessuna compenetrazione da dritti e piegati, snodi e perline che trattengono.

## Rigenerare

```bash
python3 hamburger_antistress.py
python3 snodati.py            # 3MF di pesciolino e polpo
python3 snodati.py pose       # pose per i rendering
python3 portachiavi_polpo.py  # (e 'posa' per i rendering; render_pk.py)
python3 snodati2.py [pose]    # serpente, drago, hot dog
python3 patatine_ciondolo.py
python3 rotondi.py [pose]     # serpente e hot dog tondi
python3 calamaro.py [posa]
blender -b -P render_gadget.py -- coppia out.png 96          # chiuso | esteso | coppia | sotto
blender -b -P render_snodati.py -- polpo coppia out.png 80   # pesce | polpo ; dritto | piegato | coppia
```
