# Happy Birthday<3 in un QR

Tutto il gioco del 2022 sta in un solo QR. Non servono internet, server o app da installare.

> [!WARNING]
> **Sul telefono questa versione per ora non funziona.** Su un Galaxy A56 il gioco non parte con Chrome, e nemmeno incollando il testo in Firefox o in Edge. Qui c'era scritto di usare Condividi > Chrome: era sbagliato, e lo sono anche le istruzioni stampate nel PDF. Cause e prove sono in [STRESS.md](STRESS.md).

## Giocare
**Sul computer** apri `sviluppo/gioco-sviluppo.html` con Microsoft Edge. In Firefox non parte.

**Sul telefono** aspetta la versione corretta. Il QR si potrà aprire così: copia tutto il testo che contiene, incollalo nella barra degli indirizzi di Firefox o di Edge e premi Vai. Chrome fa partire una ricerca.

| | Telefono | Computer |
|---|---|---|
| Guidare la moto | trascina il dito e tienilo giù | frecce |
| Ripartire dopo la caduta | un tocco | SPAZIO |

I missili non fanno danni: era così anche nell'originale. Si perde solo scendendo sotto la strada.

## File
- `qr/`: QR in PNG, SVG e PDF A4, testo esatto contenuto nel QR (`payload.txt`), misure
- `src/gioco.js`: sorgente leggibile e commentato
- `sviluppo/gioco-sviluppo.html`: versione da aprire con un doppio clic; `codice-compresso.txt`: il codice che finisce nel QR
- `confronto/affiancati.png`: originale sopra, replica sotto
- `DOCUMENTAZIONE.md`: misure, scelte, prove, differenze dall'originale
- `STRESS.md`: tutte le prove, fallimenti compresi; script e rapporti sono in `stress/`

## Rigenerare
```
npm install
node build.mjs
pip install segno zxing-cpp pyzbar opencv-python-headless pillow numpy playwright pymupdf
python genera_qr.py
python verifica_qr.py
python collaudo.py
python stampa.py
```
Le prove nel browser usano Microsoft Edge.
