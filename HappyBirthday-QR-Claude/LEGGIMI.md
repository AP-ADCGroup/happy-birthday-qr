# Happy Birthday<3 in un QR

Tutto il gioco del 2022 sta in un solo QR. Non servono internet, server o app da installare.

## Giocare
1. Stampa `qr/HappyBirthday-QR-A4.pdf` al 100%, senza "adatta alla pagina" (QR largo 17 cm).
2. Apri la Fotocamera e inquadra tutto il codice.
3. Nel riquadro che compare tocca **Condividi** e scegli **Chrome**.
4. Tocca lo schermo: partono musica e schermo intero. Tieni il telefono in orizzontale.

Se manca "Condividi": tocca **Copia**, apri il browser e incolla nella barra degli indirizzi.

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
