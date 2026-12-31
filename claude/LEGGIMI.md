# Happy Birthday<3 in un QR

Tutto il gioco del 2022 sta in un solo QR. Per giocare non servono internet né server.

> [!WARNING]
> **Sul telefono questa versione per ora non funziona.** Su un Galaxy A56 non parte con nessun browser provato: Chrome, Firefox ed Edge. Un [QR di prova](stress/versione-di-prova/QR-di-prova.png) corretto invece funziona, con Firefox e con Edge. Cause e prove sono in [STRESS.md](STRESS.md).
>
> Qui c'era scritto di usare Condividi > Chrome: era sbagliato, e lo sono anche le istruzioni stampate nel PDF.

## Giocare
**Sul computer** scarica tutto il progetto (su GitHub: Code > Download ZIP) ed estrailo. Poi apri `sviluppo/gioco-sviluppo.html` con Microsoft Edge: in Firefox non parte, e il file da solo non basta.

**Sul telefono** Android, con il QR di prova:
1. Inquadra il QR e copia tutto il testo. Non usare "Condividi".
2. Incollalo nella barra degli indirizzi di Firefox o di Edge e premi Vai. Chrome non va bene: fa partire una ricerca.
3. Tocca lo schermo: partono musica e schermo intero, e l'immagine gira in orizzontale.

L'iPhone non è ancora stato provato.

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
