# Prodotti per Shopify

- `prodotti_shopify_senza_foto.csv`: 16 prodotti, 328 varianti, prezzi finali **senza IVA** (regime forfettario).
- `foto_prodotti.zip` / `foto/`: 104 foto JPG, già col nome giusto per il CSV.
- `genera_csv.py`: rigenera tutto (prezzi e testi sono in cima al file).

## Come si importa
1. **Foto prima:** Shopify → *Contenuti → File* → trascina tutte le foto dello zip.
2. Copia l'indirizzo di una foto (icona link) e mandalo a Claude: si rigenera `prodotti_shopify.csv` **con le foto**.
3. Shopify → *Prodotti → Importa* → carica il CSV.
   (Si può importare anche subito quello senza foto e aggiungerle a mano, ma è più lungo.)

## Collezioni automatiche (per tag)
| Collezione | Condizione |
|---|---|
| Bomboniere Comunione e Cresima | tag = comunione **oppure** cresima |
| Primo Compleanno | tag = compleanno |
| Vasi e Piantine | tag = vasi |
| Battesimo e Nascita | tag = battesimo |
| Idee Regalo | tag = idee regalo |

## Note
- Nessun magazzino: tutto è fatto su ordinazione («continua a vendere» attivo).
- Pesi indicativi per le tariffe di spedizione: da pesare i pezzi veri.
- Nome, data, colore e scritta: servono i campi di personalizzazione sulla pagina prodotto (passo successivo).
- Mancano ancora i prodotti senza prezzo: Natale, decorazioni torte, prodotti per attività.

## Correzione foto vasi (v3)
Le foto dei vasi avevano lo sfondo trasparente (bianco su bianco) e quelle «con piantina» mostravano solo la piantina.
Ora: render a colori (vasi-geometrici/render_negozio.py), un colore per stile, ombra morbida su fondo #F3ECE6. File con suffisso `-v3`.
`foto_vasi_v3.zip` (57 foto) + `correzione_vasi.csv` (i 6 prodotti dei vasi).
