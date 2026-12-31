# Happy Birthday<3 in un QR

Tutto il gioco del 2022 sta in un solo QR. Per giocare non servono internet né server.

## Giocare

### Su iPhone, con Comandi Rapidi

L'app **Comandi Rapidi** è già sull'iPhone. Il comando si prepara una volta sola:

1. Apri **Comandi Rapidi**, tocca **+** e aggiungi l'azione **Scansiona un codice a barre o QR**.
2. Aggiungi l'azione **URL**. Nel suo campo metti solo la variabile **Codice a barre/QR**, cioè il risultato della scansione.
3. Aggiungi l'azione **Apri URL**: usa il risultato del passo 2.

Per giocare avvia il comando e inquadra tutto il QR, bordo bianco compreso. La prima volta l'iPhone può chiedere qualche permesso: consenti. Il gioco si apre in Safari: tocca lo schermo per la musica e gira il telefono in orizzontale. Per rigiocare ricarica la pagina.

Puoi anche aggiungere il comando alla schermata Home, come se fosse un'app.

Se hai già creato questo comando per la versione di ChatGPT, va bene anche per questa.

**Senza comando** puoi provare così: con la Fotocamera tocca il simbolo piccolo in basso a destra e scegli **Copia**, poi in Safari tieni premuta la barra degli indirizzi e scegli **Incolla e naviga**. La scritta gialla della Fotocamera invece avvia solo una ricerca.

### Su Android, con Firefox o Edge

1. Inquadra tutto il QR con la fotocamera e copia il testo che compare.
2. Incollalo nella barra degli indirizzi di Firefox o di Edge e premi Vai.
3. Tocca lo schermo: parte la musica e l'immagine dovrebbe girare in orizzontale. Se non succede, gira il telefono.

Chrome non va bene: al posto del gioco fa partire una ricerca. Non usare nemmeno "Condividi".

### Sul computer

[Scarica lo ZIP](https://github.com/AP-ADCGroup/happy-birthday-qr/archive/refs/heads/modello/claude.zip), estrailo e fai doppio clic su `claude/sviluppo/gioco-sviluppo.html`. Il file da solo non basta.

> [!NOTE]
> **Questa versione non è ancora stata provata su un telefono.** La precedente, su un iPhone 11, faceva partire una ricerca al posto del gioco. Il comando descritto qui sopra ha funzionato su quell'iPhone con il QR di ChatGPT, e ora anche questo QR ha la forma che serve. Per Android le correzioni sono state provate su un Galaxy A56 con un [QR di prova](stress/versione-di-prova/QR-di-prova.png). La storia completa è in [STRESS.md](STRESS.md).

### Comandi di gioco

| | Telefono | Computer |
|---|---|---|
| Guidare la moto | trascina il dito e tienilo giù | frecce |
| Ripartire dopo la caduta | un tocco | SPAZIO |

I missili non fanno danni: era così anche nell'originale. Si perde solo scendendo sotto la strada.

## File
- `qr/`: QR in PNG, SVG e PDF A4, testo esatto contenuto nel QR (`payload.txt`), misure, mappa a colori dello spazio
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
python strumenti/mappa-colori.py
```
Le prove nel browser usano Microsoft Edge.
