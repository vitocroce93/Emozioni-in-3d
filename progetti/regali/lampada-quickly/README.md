# Lampada «QUICKLY» (regalo)

![Lampada](anteprime/confronto.png)

Lunga **25 cm** (quasi tutto il piatto della P2S), alta **7,5 cm** e profonda 2,8 cm. Le lettere sono avvicinate e allungate in verticale (stile condensato da insegna) per arrivare a quell'altezza. Il guscio nero è un blocco unico, quasi rettangolare: sopra e sotto è dritto, alle due estremità segue la Q e la Y. Dentro c'è un unico vano per i LED; davanti le lettere arancioni sono incastrate a filo. Ha il fondo dritto, quindi sta in piedi su una mensola; dietro ha 2 asole per appenderla al muro e il marchio **Emozioni in 3D** inciso, grande in proporzione alla lampada (circa 1/5 della lunghezza).


## Pezzi (`stampa/`)

| File | Colore | Come si stampa |
|---|---|---|
| `1_guscio_nero.3mf` | nero (Matte Carbone) | col frontale sul piatto. Il frontale ha i buchi esattamente a forma di lettera; dietro c'è un unico vano. |
| `2_lettere_arancioni.3mf` | arancione | col lato a vista sul piatto. Spesse 1,2 mm per far passare la luce, con un bordino dietro che le ferma. |
| `3_retro_nero.3mf` | nero | col marchio sul piatto, labbro in su. È già disegnato specchiato: girato, combacia col guscio. Ha il foro Ø 7 mm per il cavo e le asole. |

Non servono supporti, e ogni pezzo è di un colore solo.

## Montaggio

1. Infila le lettere arancioni nei buchi del guscio, da dietro. Restano a filo col frontale. Se ballano, metti una goccia di colla sul bordino.
2. Dentro metti un **filo LED a micro-led** (filo di rame, USB 5 V, 2–3 m, luce bianca calda o arancione). Il vano è unico, quindi si sistema facilmente dietro tutte le lettere. Fissalo con qualche punto di colla a caldo sul retro.
3. Fai uscire il cavo dal foro del retro e chiudi il retro: il labbro entra a pressione nel guscio.

## Consigli

- **Lettere più trasparenti**: in Bambu Studio usa riempimento 100% e motivo «concentrico». Se la luce resta debole, metti `LETT = 0.8` in `genera_lampada.py` e rigenera.
- **Gioco**: le lettere hanno 0,15 mm di gioco per lato (`GIOCO`), il retro 0,15 mm.
- Il carattere è Liberation Sans Bold, un po' ingrossato; la coda della Q è ridisegnata (diagonale, attraversa l'anello) per riconoscerla bene anche accesa.

```bash
python3 genera_lampada.py                      # QUICKLY, 25 cm
python3 genera_lampada.py --testo "ALTRO" --lungo 200
```
