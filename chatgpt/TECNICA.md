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

**Alternative misurate**. I sette file compressi occupano 9.584.086 byte nei flussi dello ZIP, senza intestazioni. Una singola schermata statica WebP a qualità 1, metodo 6 di Pillow, richiede già 9.602 byte e mancano animazione e logica. Un programma Canvas ricostruito e racchiuso in HTML Base64 costa 6.342 byte ASCII e 50.746 bit QR. Anche usando DEFLATE e Base64, il solo flusso compresso occupa 3.388 caratteri e 27.124 bit. Ho scelto la grafica procedurale con DEFLATE e base 41, per sfruttare il modo alfanumerico. Un eseguibile binario richiederebbe un interprete con accesso ai byte grezzi. Un comune lettore può invece copiare il testo scelto.

Il codice assemblato commentato misura 8.335 byte. Rimuovendo commenti e indentazione restano 4.717 byte, incluso il suffisso di build. Il gioco, i comandi e le primitive occupano 1.159 byte, la città e la strada 2.297, le sagome 900 e la musica 361. La compressione congiunta con zlib 9 richiede 2.582 byte. Zopfli a 100 iterazioni ne richiede 2.540 inclusi intestazione e controllo Adler-32. Le quote compresse per risorsa non sono additive.

Ogni parola little-endian di due byte diventa tre simboli, perché 41³ supera 65.535. I 3.810 caratteri risultanti più 283 byte per formato e decodificatore formano **4.093 byte ASCII**. L'alfabeto è dentro il QR. Il documento converte le triplette in Uint16Array, usa Response in memoria e [DecompressionStream](https://developer.mozilla.org/en-US/docs/Web/API/DecompressionStream) per espandere il codice, poi lo esegue. Servono un dispositivo little-endian, JavaScript, Canvas 2D, Path2D e un browser recente con unità CSS dvh. La musica usa Web Audio quando disponibile. Nessun fetch, server, memoria locale o cache. La futura disponibilità delle API non si può garantire.

**QR 40-L** da 177 × 177 moduli, maschera 3, 23.208 bit con intestazioni su 23.648 (98,1394%). Restano 440 bit per terminazione e riempimento. La versione 39-L offre 22.496 bit, la 40-M 18.672. I sei segmenti sono byte 83, alfanumerico 3.810, byte 56, numerico 10, alfanumerico 31, byte 103. Il massimo in modalità solo byte è 2.953. [Capacità DENSO WAVE](https://www.qrcode.com/en/about/version.html) e [dettagli di stampa](QR.md).

## Apertura offline su iPhone

Su iPhone 11 l’utente ha confermato l’avvio con la [procedura in Comandi Rapidi](README.md#su-iphone-con-comandi-rapidi). La sequenza **Scansiona un codice a barre o QR → URL → Apri URL** passa l’intero risultato della scansione al browser senza usare il campo di ricerca. Con il QR precedente, la scansione diretta e l’incolla in Safari e Chrome avevano avviato una ricerca. La conferma riguarda il percorso con le tre azioni. La versione di iOS e lo stato delle connessioni durante la prova fisica non sono stati registrati.

Il codice precedente era lungo 4.163 caratteri. Si è scesi sotto 4.096 come precauzione per i campi di testo. Non abbiamo misurato una soglia di iOS che spieghi la ricerca. Il segno `+` del decodificatore è ora scritto come `%2B`. La decodifica percentuale semplice e quella che tratta un più letterale come spazio restituiscono lo stesso HTML di 4.056 byte. La variante Base64 della guida si costruisce **sul telefono dopo la lettura**, partendo da questo HTML.

Il canvas occupa il viewport. `object-fit:contain` centra l'immagine a proporzioni costanti e i gesti rimangono attivi anche sulle bande nere. Per ridurre il codice si usano le coordinate locali della torta e si ripristina la trasformazione dopo ciascuna sagoma. Per un fotogramma fissato con moto a (240,140) e coppia a (800,150) il PNG prodotto dal canvas coincide con quello della versione precedente in ciascuno dei tre motori di prova.

## Fedeltà e differenze

- Titolo, risoluzione, ordine di disegno, avvio senza menu, posizione iniziale (1,250), torta a (690,320), assenza di punteggi e bordi liberi sono conservati. La moto si muove di un pixel per asse, anche in diagonale. La strada scorre di tre pixel e dopo −120 torna a zero. I missili nascono tra 800 e 950 e tra 150 e 200 inclusi, avanzano di −3, il secondo è a (+150,+25). Il prossimo gruppo nasce quando l'ultimo è sotto x=150 prima del movimento.
- In ouch la larghezza della moto è usata anche in verticale. Per un ostacolo a quota b servirebbero insieme y > b−5 e y < b−15. L'urto è impossibile. space riceve x, imposta un flag senza conseguenze visive. Le variabili inutilizzate e le coppie ormai uscite sono eliminate. Il generatore casuale cambia, gli intervalli restano invariati.
- A y=300 la moto è coperta dalla strada. Oltre 300 la scena si ferma fino a spazio o a un nuovo tocco. Al riavvio Python disegna subito i missili già spostati di 3 con strada a zero. La replica riparte dallo stato iniziale e riprende lo scorrimento al passo successivo. La chiusura è gestita dal browser. Il gesto ha una zona neutra di 8 pixel CSS per asse.
- I 200 passi/s nominali sono simulati a intervalli di 5 ms, con massimo 100 ms di recupero per fotogramma. Il display può presentare meno immagini. Il vecchio Clock ricreato ad ogni giro aggiungeva l'attesa al lavoro di disegno. La velocità effettiva del PC del 2022 è ignota.
- Città, neon e asfalto sono approssimazioni deterministiche. Mancano dettagli e prospettiva del dipinto, cambiano i caratteri e l'antialiasing. [Confronto interattivo](confronto/index.html) su fotogramma ricostruito con pygame-ce 2.5.9. Errore medio assoluto RGB 27,43/255, sfondo 33,02, strada 13,56. Intersezione su unione delle maschere alfa ≥128 prima delle occlusioni 95,51% moto, 98,55% missile, 98,66% torta.
- [Riduzione musicale](audio/README.md) da 15,238 s in loop con 64 eventi derivati dal brano, in mono a 8.400 Hz. Parte al primo rilascio o tasto. Mancano introduzione, parte della polifonia, timbri originali e variazioni. Continua durante l'arresto.

## Prove e riproduzione

- [Rapporto QR](qr-report.json). PNG 3.780 × 3.780 a 600 dpi e SVG rasterizzato identici. ZXing-C++ ha restituito i byte esatti in 20/22 letture, fallendo entrambe le prospettive a 2 px/modulo. OpenCV ArUco riesce a 5 px/modulo, il rilevatore classico non individua il codice. PDF A4 decodificato per intero a 300 dpi con PDFium. I risultati storici di Poppler e ZXing Java riguardano il QR precedente.
- [Prova dal solo PNG](test-browser.json) con Playwright su Windows. WebKit 27.2 ed Edge 159.0.4402.78 in modalità mobile e Firefox 162.0.1 desktop, contesti nuovi offline, nessuna richiesta esterna. Test di tastiera, tap, trascinamento touch emulato su Edge e mouse sugli altri motori, arresto e riavvio. WebKit ha eseguito anche l'URL Base64 e i test a 414 × 896 e 896 × 414. Audio verificato su Edge e Firefox. La build Windows di WebKit non espone Web Audio, quindi il gioco continua in silenzio. Playwright usa `page.goto`, senza passare da Fotocamera, Comandi Rapidi o barra degli indirizzi.
- [Parità](confronto/parita.json). In 6.000 passi simulati fino a y=300, con identici input e numeri casuali, zero divergenze nella posizione della moto, nella strada, nelle coppie utili e nelle coordinate di disegno. Sono incluse 1.471 sovrapposizioni di rettangoli. Il test estrae con AST le funzioni e il corpo del ciclo originale verificato per hash. La perdita e il riavvio sono verificati separatamente in collaudo.py.

Comandi nella cartella del progetto, verificati con Python 3.12.16 per build, stampa e test del browser. Le dipendenze servono solo allo sviluppo. La rigenerazione del QR non accede al backup.

```powershell
python -m pip install -r requirements.txt
python build.py
python qr.py verify
python stampa.py
python -m playwright install firefox webkit
python collaudo.py webkit msedge firefox
```

Il comando di prova presuppone che Edge sia disponibile sul PC. Per provare solo WebKit usare `python collaudo.py webkit`. Per usare una cache locale impostare `$env:PLAYWRIGHT_BROWSERS_PATH="$PWD/.work/pw"` prima di installare e avviare i browser. Per il controllo Java opzionale usare JDK 17 e ZXing Core 3.5.3, comandi in Leggi.java. Solo per i confronti con il backup, lasciare lo ZIP originale nella cartella superiore ed eseguire `python confronta.py`, `python parita.py` e `python audio/analizza.py`.

**Recupero**. Con il solo PNG e qr.py, Pillow e zxing-cpp, eseguire `python qr.py decode`. Si ottengono decoded.txt e gioca.html, il documento esatto dopo decodifica percentuale. Il codice è nei file gioco.js, scenario.js, sprites.js e audio/musica.js. sviluppo.html è l'assemblato leggibile. gioco.min.js è il codice effettivo dopo espansione, gioco.zlib il suo flusso compresso. payload.txt è il testo esatto senza ritorno a capo. [Misure di costruzione](build-report.json).

SHA-256 del testo recuperato e di payload.txt

`d8e592449162e744d4d8611eb9e5a96bf2afe729b7b54223d7e539e4be0f5452`

