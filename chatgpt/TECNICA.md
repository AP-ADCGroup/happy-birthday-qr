# Come è stato conservato il gioco

## Dall'originale alla carta

I due ZIP da 23.513.216 byte hanno lo stesso SHA-256. Lo ZIP sviluppa 43.340.640 byte in 1.726 file. La cartella su H contiene 43.343.752 byte in 1.727 file. Cambiano solo le impostazioni dell'IDE e un esperimento scratch.py, estraneo al gioco. L'ambiente incluso è CPython 3.10.4 e Pygame 2.1.2. L'installazione automatica delle dipendenze in main.py non è stata lanciata. [Inventario, hash e misure](confronto/risultati.json).

| File in uso | Byte | Trattamento originale |
|---|---:|---|
| main.py | 3.914 | finestra 780 × 400 |
| sfondo.png | 7.646.394 | 3840 × 2160 portato a 1000 × 350 e ritagliato |
| moto2.png | 36.893 | 1024 × 583 portato a 100 × 52 |
| obstacle.png | 3.625 | 512 × 512 portato a 80 × 80 |
| cake.png | 18.930 | 512 × 512 portato a 50 × 50 |
| street.png | 114.160 | 900 × 137, visibili i primi 100 pixel in altezza |
| song.mp3 | 1.768.803 | stereo 44.100 Hz, 55,275 s |
| Totale | 9.592.719 | file identici in entrambe le sorgenti |

**Alternative misurate**. I sette file compressi occupano 9.584.086 byte nei flussi dello ZIP, senza intestazioni. Una singola schermata statica WebP a qualità 1, metodo 6 di Pillow, richiede già 9.602 byte e mancano animazione e logica. Un programma Canvas ricostruito e racchiuso in HTML Base64 costa 6.482 byte ASCII e 51.816 bit QR. Anche usando DEFLATE e Base64, il solo flusso compresso occupa 3.452 caratteri e 27.636 bit. Ho scelto la grafica procedurale con DEFLATE e base 41, per sfruttare il modo alfanumerico. Un eseguibile binario richiederebbe un interprete con accesso ai byte grezzi. Un comune lettore può invece copiare il testo scelto.

**Ottimizzazione**. Primo prototipo da 2.150 byte DEFLATE raw. Ho aggiunto insegne, dettagli dei veicoli, riflessi, finestre e texture. Il codice assemblato commentato misura 8.253 byte. Rimuovendo commenti e indentazione restano 4.821 byte. Di questi, 1.187 gestiscono gioco, comandi e primitive, 2.306 disegnano città e strada, 967 le sagome (388 moto, 153 missile, 426 torta), 361 la musica incluso un separatore. Le risorse procedurali occupano quindi 3.634 byte, inclusi i 64 della tabella musicale. Non ci sono immagini o MP3 esterni. La compressione congiunta con zlib 9 richiede 2.635 byte, Zopfli a 35 iterazioni 2.588 byte inclusi intestazione e controllo Adler-32. Le quote compresse per risorsa non sono additive.

Ogni parola little-endian di due byte diventa tre simboli, perché 41³ supera 65.535. I 3.882 caratteri risultanti più 281 byte per formato e decodificatore formano **4.163 byte ASCII**. L'alfabeto è dentro il QR. Il documento converte le triplette in Uint16Array, usa Response in memoria e [DecompressionStream](https://developer.mozilla.org/en-US/docs/Web/API/DecompressionStream) per espandere il codice, poi lo esegue. Servono un dispositivo little-endian, JavaScript, Canvas 2D, Path2D, Web Audio e un browser recente con unità CSS dvh. Nessun fetch, server, memoria locale o cache. La futura disponibilità delle API non si può garantire.

**QR 40-L** da 177 × 177 moduli, maschera 3, 23.588 bit con intestazioni su 23.648 (99,7463%). Restano 60 bit per terminazione e riempimento. La versione 39-L offre 22.496 bit, la 40-M 18.672. I sei segmenti sono byte 83, alfanumerico 3.882, byte 54, numerico 10, alfanumerico 31, byte 103. Il massimo in modalità solo byte è 2.953. [Capacità DENSO WAVE](https://www.qrcode.com/en/about/version.html) e [dettagli di stampa](QR.md). Fra 12 ordinamenti dell'alfabeto ho selezionato il primo che ha superato anche le sei letture frontali Java, mantenendo la selezione automatica della maschera di Segno.

## Fedeltà e differenze

- Titolo, risoluzione, ordine di disegno, avvio senza menu, posizione iniziale (1,250), torta a (690,320), assenza di punteggi e bordi liberi sono conservati. La moto si muove di un pixel per asse, anche in diagonale. La strada scorre di tre pixel e dopo −120 torna a zero. I missili nascono tra 800 e 950 e tra 150 e 200 inclusi, avanzano di −3, il secondo è a (+150,+25). Il prossimo gruppo nasce quando l'ultimo è sotto x=150 prima del movimento.
- In ouch la larghezza della moto è usata anche in verticale. Per un ostacolo a quota b servirebbero insieme y > b−5 e y < b−15. L'urto è impossibile. space riceve x, imposta un flag senza conseguenze visive. Le variabili inutilizzate e le coppie ormai uscite sono eliminate. Il generatore casuale cambia, gli intervalli restano invariati.
- A y=300 la moto è coperta dalla strada. Oltre 300 la scena si ferma fino a spazio o a un nuovo tocco. Al riavvio Python disegna subito i missili già spostati di 3 con strada a zero. La replica riparte dallo stato iniziale e riprende lo scorrimento al passo successivo. La chiusura è gestita dal browser. Il gesto ha una zona neutra di 8 pixel CSS per asse.
- I 200 passi/s nominali sono simulati a intervalli di 5 ms, con massimo 100 ms di recupero per fotogramma. Il display può presentare meno immagini. Il vecchio Clock ricreato ad ogni giro aggiungeva l'attesa al lavoro di disegno. La velocità effettiva del PC del 2022 è ignota.
- Città, neon e asfalto sono approssimazioni deterministiche. Mancano dettagli e prospettiva del dipinto, cambiano i caratteri e l'antialiasing. [Confronto interattivo](confronto/index.html) su fotogramma ricostruito con pygame-ce 2.5.9. Errore medio assoluto RGB 27,43/255, sfondo 33,02, strada 13,56. Intersezione su unione delle maschere alfa ≥128 prima delle occlusioni 95,51% moto, 98,55% missile, 98,66% torta.
- [Riduzione musicale](audio/README.md) da 15,238 s in loop con 64 eventi derivati dal brano, in mono a 8.400 Hz. Parte al primo rilascio o tasto. Mancano introduzione, parte della polifonia, timbri originali e variazioni. Continua durante l'arresto.

## Prove e riproduzione

- [Rapporto QR](qr-report.json). PNG 3.780 × 3.780 a 600 dpi e SVG rasterizzato identici. ZXing-C++ ha restituito i byte esatti in 20/22 letture, fallendo entrambe le prospettive a 2 px/modulo. OpenCV ArUco riesce a 5 px/modulo, il rilevatore classico non individua il codice. PDF A4 decodificato per intero a 300 dpi con PDFium e Poppler. ZXing Java 3.5.3 riconosce una URI esatta a 20, 10, 5, 4, 3 e 2 px/modulo frontali. Non ha letto le 12 prospettive simulate, quindi tenere la fotocamera parallela è importante.
- [Prova dal solo PNG](test-browser.json). Cartella isolata con immagine e collaudo.py. Edge 159.0.4402.78 con emulazione mobile e Firefox 162.0.1 desktop, contesti nuovi offline, nessuna richiesta esterna. Navigazione diretta tramite Playwright, schermi 850 × 350 e 390 × 820, tasti, tap, trascinamento touch emulato su Edge e mouse su Firefox, stop, riavvio, buffer audio attivo. Non si sono provati barra degli indirizzi Android, A56, fotocamera o carta fisica.
- [Parità](confronto/parita.json). In 6.000 passi simulati fino a y=300, con identici input e numeri casuali, zero divergenze nella posizione della moto, nella strada, nelle coppie utili e nelle coordinate di disegno. Sono incluse 1.471 sovrapposizioni di rettangoli. Il test estrae con AST le funzioni e il corpo del ciclo originale verificato per hash. La perdita e il riavvio sono verificati separatamente in collaudo.py.

Comandi nella cartella del progetto con Python 3.13.1. Le dipendenze servono solo allo sviluppo. Nel workspace è già disponibile il Python di `../.venv/Scripts/python.exe`. Per un nuovo ambiente installare le librerie da requirements.txt. La rigenerazione del QR non accede al backup.

```powershell
python -m pip install -r requirements.txt
python build.py
python qr.py verify
python stampa.py
python collaudo.py msedge
```

Per ripetere anche Firefox con la versione Playwright installata usare `python collaudo.py msedge firefox`. In questa postazione impostare prima `$env:PLAYWRIGHT_BROWSERS_PATH="$PWD/../.work/pw"`. In un ambiente nuovo si può installare il browser di test con `python -m playwright install firefox`. Per il controllo Java opzionale usare JDK 17 e ZXing Core 3.5.3, comandi in Leggi.java. Solo per i confronti con il backup, lasciare lo ZIP originale nella cartella superiore ed eseguire `python confronta.py`, `python parita.py` e `python audio/analizza.py`.

**Recupero**. Con il solo PNG e qr.py, Pillow e zxing-cpp, eseguire `python qr.py decode`. Si ottengono decoded.txt e gioca.html, il documento esatto dopo decodifica percentuale. Il codice è nei file gioco.js, scenario.js, sprites.js e audio/musica.js. sviluppo.html è l'assemblato leggibile. gioco.min.js è il codice effettivo dopo espansione, gioco.zlib il suo flusso compresso. payload.txt è il testo esatto senza ritorno a capo. [Misure di costruzione](build-report.json).

SHA-256 del testo recuperato e di payload.txt

`f8bfc3bdba5d5e6b81919a7a904b720974433c102b1ece1d31bdbfef8915bf07`

