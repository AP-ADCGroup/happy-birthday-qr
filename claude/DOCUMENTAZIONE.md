# Documentazione tecnica

## Risultato: categoria B
Scansione offline con una minima interazione in più: Condividi > Chrome. È un compromesso rispetto alla categoria A (avvio immediato), che ho cercato e non ho potuto raggiungere:

| Strada verso l'avvio diretto | Esito | Come lo so |
|---|---|---|
| Aprire `data:` dalla fotocamera | nessuna app lo gestisce ("No activities found") | interrogazione di un Galaxy S23 Ultra reale, Android 17 |
| `googlechrome://navigate?url=` | accetta solo http/https | codice sorgente di Chrome 159 |
| Link interni di Samsung Browser | nel percorso analizzato rifiuta `data:` di proposito | analisi pubblica (blog.voorivex.team, CVE-2025-58485); non provato |

Condividi > Chrome dovrebbe funzionare perché Chrome 159 tratta il testo condiviso come se fosse scritto nella barra degli indirizzi e ammette `data:` (`IntentHandler.java`, `url_util.cc`). La fotocamera Samsung mostra "Condividi" da One UI 6.1 in poi (codice dell'app 17.0.00.43). Il payload contiene di proposito una `@` dopo i due punti: così la fotocamera lo tratta come testo e propone "Condividi" anche dal riquadro rapido "Scansiona QR".

## Misure
| Originale | Byte |
|---|---|
| Cartella completa, 1.727 file (con ambiente Python) | 43.343.752 |
| Archivio zip | 23.513.216 |
| sfondo.png / street.png / moto2.png | 7.646.394 / 114.160 / 36.893 |
| cake.png / obstacle.png | 18.930 / 3.625 |
| song.mp3 / main.py | 1.768.803 / 3.914 |
| **Solo gioco (codice, immagini, musica)** | **9.592.719** |

| Nel QR | Byte |
|---|---|
| Decodificatore e involucro HTML, non compressi | 346 |
| Codice, musica compresa: 2.422 caratteri + testata dell'immagine | 1.470 |
| Sprite (moto, missile, torta) | 317 |
| Sfondo AV1 (772) + coda del contenitore (25) | 797 |
| **Totale con le intestazioni del QR** | **2.946 su 2.956 (99,67%)** |

- QR versione 40 (177x177 moduli), correzione L, maschera 2, segmenti byte + numerico + byte
- 6.569 caratteri, SHA-256 `c814a68467dcd4476060d16eb882303b5bf2de886ed3a198e89fffd2a1ff9583`
- Stampa consigliata: 17 cm (0,92 mm per modulo). Più piccolo è possibile, ma non l'ho provato su carta.

## Approcci confrontati
| Approccio | Esito |
|---|---|
| Programma eseguibile o Python nel QR | richiede un interprete o un'installazione: categoria D |
| Pagina `data:` con sfondo a rettangoli | 300 rettangoli, circa 1,1 KB stimati: 17,8 dB |
| Pagina `data:` con sfondo WebP | 1.172 byte: 18,5 dB |
| **Pagina `data:` con sfondo AV1** | **772 byte: 19,0 dB. Scelto** |

## Come funziona
1. I dati sono un unico numero in cifre decimali: la modalità numerica del QR è efficiente al 99,7%.
2. Un decodificatore aritmetico adattivo di circa 300 caratteri ne ricava il codice e gli sprite. Ciò che resta è l'immagine AV1, decodificata dal browser.
3. La strada e le finestre accese sono generate dal codice.
4. La musica è trascritta da `song.mp3` (126 BPM, Fa maggiore) e sintetizzata all'avvio: 55,275 s in ciclo, come l'originale.

## Ottimizzazioni principali
| Intervento | Effetto |
|---|---|
| Via `with(Math)`, audio a 24 kHz | caricamento da 10 s a 0,6 s (sul PC) |
| Passo di apprendimento decrescente nel compressore | circa -43 byte |
| Contenitore AVIF ridotto al minimo | circa 115 byte in tutto |
| Sfondo da 1.036 a 772 byte | -0,4 dB; lo spazio è andato a insegne e finestre |
| Maschera scelta in base alla leggibilità | OpenCV passa da "non letto" a "identico" |

## Prove eseguite
| Prova | Esito |
|---|---|
| Rilettura del PNG con ZXing, ZBar, OpenCV | identico 3/3 |
| Rilettura del PDF a 200 dpi (ZXing) | identico |
| Foto simulate (inclinazione, sfocatura, rumore, ombre), 3-6 pixel per modulo | ZXing 48/48, ZBar 5/48 |
| Gioco avviato dal solo testo riletto, senza rete, in Edge 159 che simula lo schermo dell'A56 | 18/18 (`qr/collaudo.json`) |
| Musica: scarto ritmico / somiglianza melodica / volume medio | 0 ms / 0,87 su 1 / 0,193 contro 0,195 |
| Due build consecutive | file identici |

**Non provato:** scansione di un foglio stampato, esecuzione su un telefono vero (A56 compreso), Samsung Browser, comparsa di "Condividi" sull'A56. ZBar è debole con le foto inclinate: meglio la fotocamera del telefono che un'app basata su ZBar.

## Stranezze dell'originale conservate
- **I missili non colpiscono mai.** `ouch()` usa la larghezza della moto (100) al posto dell'altezza: servirebbe `y-5 < moto < y-15`, impossibile.
- La moto può uscire dallo schermo a sinistra, a destra e in alto.
- La strada scatta indietro ogni 120 pixel.
- Alla caduta l'immagine si blocca e la musica continua.
- `tick(200)` non regola a 200 fps: su questo PC l'originale gira a circa 107. La replica usa sempre 107 passi al secondo.

## Differenze dall'originale
- **Sfondo:** molto più sfocato. Si riconoscono composizione, colori e torri; si perdono dettagli, volti e scritte piccole. "softsys" e "DATA INC" sono riscritte con un carattere di sistema. Le finestre accese sono casuali e cambiano a ogni avvio.
- **Strada:** stessa luminosità e stessa grana, ma non gli stessi granelli. La riga gialla è regolare e mancano due trattini bianchi.
- **Sprite:** forma originale con bordi netti, senza semitrasparenze; colori della torta arrotondati (al massimo 11 livelli su 255).
- **Musica:** risintetizzata in mono. Stesse note, stesso tempo e stessa struttura, timbri simili ma non uguali. Manca il breve passaggio di tre note a metà.
- **Avvio della musica:** al primo tocco, perché i browser vietano l'audio automatico.
- **Aggiunte per il telefono:** guida col dito, tocco al posto di SPAZIO, schermo intero. Il titolo è sopra il gioco invece che nella barra della finestra.
- **Tenendo premuto SPAZIO** mentre si cade si riparte subito; nell'originale bisognava premerlo di nuovo.

## Rigenerare anche le risorse
`strumenti/riferimenti-pygame.py` (Python 3.10, pygame 2.1.2) ricrea le immagini scalate. Poi `sfondo.py` con limite 775, `foglio-sprite.py` e `ottimizza-sprite.mjs` producono i file in `src/`.
