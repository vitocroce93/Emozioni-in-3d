# Lettere «O n e» per il fianco della torta

Lettere singole, piatte, rosse, con 3 spuntoni dietro da infilare nel fianco della torta.
Si stampano **con la faccia sul piatto** e gli spuntoni in verticale: niente supporti.

## Ordine: torta Ø 25 cm, alta 15 cm — Great Vibes (proposta 3)

![anteprima](anteprime/great_vibes_grande.jpg)

- File: `stampa/lettere_one_great_vibes_grande.3mf` (le tre lettere insieme sul piatto, 190 × 210 mm)
- O 90 × 88 mm · n 90 × 70 mm · e 90 × 112 mm · spesse 5 mm
- 3 spuntoni per lettera, Ø 5 mm alla base, lunghi 3 cm
- Circa 53 g di PLA rosso in tutto
- Sulla torta: la scritta occupa circa 28 cm di giro, la O è centrata sul fianco

Rigenerare:

```
python3 genera_lettere.py --font great_vibes --largo 90 --alto 120 --spess 5 --grasso 0.8 \
    --spuntone 30 --torta-d 250 --torta-h 150 --nome grande --stampa
```

Le proposte piccole (7,5 cm, Great Vibes e Cookie) sono in `anteprime/great_vibes.png` e `anteprime/cookie.png`
(`python3 genera_lettere.py`). I font (OFL) sono in `font/`.

## Scelta della cliente: versione piccola

![piccola](anteprime/fotomontaggio_piccola_confronto.jpg)

La cliente ha disegnato la scritta sulla foto: circa 9 × 4,5 cm. File: `stampa/lettere_one_great_vibes_piccola.3mf`
- n ed e alte uguali (31 mm, come in una scritta vera), O alta 37 mm: O 38 × 37 · n 40 × 31 · e 25 × 31 mm
- Spesse 4 mm, 3 spuntoni Ø 3 mm lunghi 2 cm; sul piatto 87 × 78 mm, circa 7 g di PLA rosso
- `python3 genera_lettere.py --font great_vibes --minuscole 31 --maiuscola 37 --largo 38 --spess 4 --grasso 0.5 --spuntone 20 --torta-d 250 --torta-h 150 --nome piccola --stampa`
- Nota: senza `--minuscole` ogni lettera viene portata alla stessa larghezza, e la e (stretta) diventa più alta della n.

## Fotomontaggio sulla torta della cliente

![confronto](anteprime/fotomontaggio_confronto.jpg)

Lettere renderizzate con la stessa prospettiva della foto (camera ricavata dai bordi della torta, `fotomontaggio.py`).
- 9 cm: `stampa/lettere_one_great_vibes_grande.3mf` (~53 g)
- 7,5 cm: `stampa/lettere_one_great_vibes_media.3mf` (~38 g)
