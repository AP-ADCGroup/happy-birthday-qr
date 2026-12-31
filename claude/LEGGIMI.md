# Happy Birthday<3 in un QR

Tutto il gioco del 2022 sta in un solo QR. Per giocare non servono internet né server.

## Giocare

**Sul telefono** servono Firefox o Edge:
1. Inquadra il QR per intero e copia tutto il testo che compare.
2. Incollalo nella barra degli indirizzi di Firefox o di Edge e premi Vai.
3. Tocca lo schermo: parte la musica e l'immagine dovrebbe girare in orizzontale. Se non succede, gira il telefono.

Chrome non va bene: al posto del gioco fa partire una ricerca. Non usare nemmeno "Condividi".

**Sul computer** [scarica lo ZIP](https://github.com/AP-ADCGroup/happy-birthday-qr/archive/refs/heads/modello/claude.zip), estrailo e fai doppio clic su `claude/sviluppo/gioco-sviluppo.html`. Il file da solo non basta.

> [!NOTE]
> La prima versione sul telefono non partiva. Le correzioni sono state provate su un Galaxy A56 con un [QR di prova](stress/versione-di-prova/QR-di-prova.png), con Firefox e con Edge. Questa versione contiene le stesse correzioni, ma non è ancora stata provata su un telefono. L'iPhone non è mai stato provato: serve almeno iOS 16.4. La storia completa è in [STRESS.md](STRESS.md).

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
- `vetrina/`: testata e animazione usate dal README del progetto
- `DOCUMENTAZIONE.md`: misure, scelte, prove, differenze dall'originale
- `STRESS.md`: le prove di questa versione e della prima, fallimenti compresi; script e rapporti sono in `stress/`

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
