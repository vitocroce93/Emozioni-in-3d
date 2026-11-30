# Hamburger antistress a fette scorrevoli – gadget compleanni PIN-UP Cafe

![Chiuso e allungato](rendering/antistress_coppia.jpg)

Hamburger (Ø 66 × 54 mm) tagliato in **8 fette inclinate a 45°**. Ogni fetta ha sotto un **perno a fungo** che sta in una **guida** della fetta inferiore:

- il fungo **scorre** lungo la guida (fino a 13 mm per fetta): tirando, l'hamburger diventa una torre lunga;
- il fungo **ruota** su se stesso: la torre si attorciglia;
- la testa del fungo è più larga del collo della guida, quindi le fette **non si staccano mai**; spingendo, torna un hamburger.

Meccanismo progettato da zero (non è il file di MakerWorld).

## Stampa (`stampa/hamburger_antistress.3mf`)

- **Un pezzo unico, già montato** (print-in-place), in piedi, **senza supporti**: tutte le superfici rivolte verso il basso sono a 45°.
- **Colori a strati** (un colore per strato, 4 slot AMS): pane 0–12 mm → carne 12–22 → formaggio 22–24,8 → insalata 24,8–28,6 → pane 28,6–54.
- Gioco tra le fette 0,4 mm, tra fungo e guida 0,35 mm.
- Strato 0,2 mm (non di più, per non saldare le fette), 2 perimetri, riempimento 10–15%.
- Appena stampato: **muovi subito tutte le fette** una per una, per staccare eventuali filamenti tra una fetta e l'altra.
- Bambu Studio potrebbe segnalare qualche spigolo "da riparare" (punti in cui due superfici si toccano in una linea): si ripara da solo, non cambia nulla.

**Controlli fatti sul modello:** le fette non si toccano né da chiuse né tutte allungate e attorcigliate; tirando una fetta il fungo la trattiene; nessun colore sospeso nel vuoto; niente sotto il piano di stampa.

Consumo stimato: 70–100 g, 3–5 ore (il valore esatto lo dà Bambu Studio). Per un gadget più veloce si può rimpicciolire.

## Rigenerare

```bash
python3 hamburger_antistress.py
blender -b -P render_gadget.py -- coppia out.png 96     # chiuso | esteso | coppia
```
