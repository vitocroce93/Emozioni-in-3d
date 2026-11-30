# Gadget compleanni – Emozioni in 3D per PIN-UP Cafe

Tutti i gadget hanno il logo **Emozioni in 3D** inciso sotto (`../../../loghi/emozioni_in_3d_*`, modulo `strumenti/marchio.py`).

## Hamburger antistress a fette scorrevoli

![Chiuso, allungato e da sotto](rendering/antistress_tavola.jpg)

Hamburger (Ø 66 × 54 mm) tagliato in **8 fette inclinate a 45°**. Ogni fetta ha sotto un **perno a fungo** che sta in una **guida** della fetta inferiore:

- il fungo **scorre** lungo la guida (fino a 13 mm per fetta): tirando, l'hamburger diventa una torre lunga;
- il fungo **ruota** su se stesso: la torre si attorciglia;
- la testa del fungo è più larga del collo della guida, quindi le fette **non si staccano mai**; spingendo, torna un hamburger.

Meccanismo progettato da zero (non è il file di MakerWorld).

## Stampa (`stampa/hamburger_antistress.3mf`)

- **Un pezzo unico, già montato** (print-in-place), in piedi, **senza supporti**: tutte le superfici rivolte verso il basso sono a 45°.
- **Colori a strati** (un colore per strato, 4 slot AMS): pane 0–12 mm → carne 12–21 → insalata 21–25 → pomodoro 25–28,6 → pane 28,6–54. Sotto: logo Emozioni in 3D inciso.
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

## Rigenerare

```bash
python3 hamburger_antistress.py
python3 snodati.py            # 3MF di pesciolino e polpo
python3 snodati.py pose       # pose per i rendering
python3 portachiavi_polpo.py  # (e 'posa' per i rendering; render_pk.py)
blender -b -P render_gadget.py -- coppia out.png 96          # chiuso | esteso | coppia | sotto
blender -b -P render_snodati.py -- polpo coppia out.png 80   # pesce | polpo ; dritto | piegato | coppia
```
