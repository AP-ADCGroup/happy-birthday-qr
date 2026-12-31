# Documentazione tecnica

## Risultato: si gioca copiando il testo del QR
Il testo va incollato nella barra degli indirizzi di Firefox o di Edge. Su un Galaxy A56 ha funzionato un QR di prova con le stesse correzioni; questa versione non è ancora stata provata su un telefono. Sul computer parte in entrambi i browser, aperta da uno strumento automatico: incollare il testo a mano lì non è stato provato.

**Rettifica del 31 dicembre 2026.** Qui c'era scritto di usare Condividi > Chrome. Era una deduzione dal codice di Chrome, mai provata, ed era sbagliata. Inoltre la prima versione sul telefono non partiva con nessun browser. Cause, prove e correzioni sono in [STRESS.md](STRESS.md).

L'avvio immediato dalla fotocamera, senza copiare niente, l'avevo cercato e non è possibile:

| Strada verso l'avvio diretto | Esito | Come lo so |
|---|---|---|
| Aprire `data:` dalla fotocamera | nessuna app lo gestisce ("No activities found") | interrogazione di un telefono Samsung vero, Android 17 |
| `googlechrome://navigate?url=` | accetta solo http/https | codice sorgente di Chrome 159 |
| Link interni di Samsung Browser | nel percorso analizzato rifiuta `data:` di proposito | analisi pubblica (blog.voorivex.team, CVE-2025-58485); non provato |

Nel codice di Chrome 159 il testo condiviso è trattato come se fosse scritto nella barra degli indirizzi, e `data:` è ammesso (`IntentHandler.java`, `url_util.cc`). Sull'A56 però Chrome fa partire una ricerca anche con un indirizzo di 17 caratteri. Il testo contiene di proposito una `@`, perché la fotocamera Samsung lo tratti come testo da copiare (codice dell'app 17.0.00.43).

## Misure
| Originale del 2022: Python e Pygame, 7 file | Byte |
|---|---|
| sfondo.png / street.png / moto2.png | 7.646.394 / 114.160 / 36.893 |
| cake.png / obstacle.png | 18.930 / 3.625 |
| song.mp3 / main.py | 1.768.803 / 3.914 |
| **Totale** | **9.592.719** |

| Nel QR | Byte |
|---|---|
| Decodificatore e involucro HTML, non compressi | 346 |
| Codice, musica compresa: 2.462 caratteri + testata dell'immagine | 1.473 |
| Sprite (moto, missile, torta) | 317 |
| Sfondo AV1 (770) + coda del contenitore (33) | 803 |
| **Totale con le intestazioni del QR** | **2.955 su 2.956 (99,98%)** |

- QR versione 40 (177x177 moduli), correzione L, maschera 2, segmenti byte + numerico + byte
- 6.591 caratteri, SHA-256 `26102363a670de36517705251793e8eb18db32a47add4c033f9792d34213ce66`
- Stampa consigliata: 17 cm (0,92 mm per modulo). Nessuna misura è stata provata su carta.

## Approcci confrontati
| Approccio | Esito |
|---|---|
| Programma eseguibile o Python nel QR | richiede un interprete o un'installazione |
| Pagina `data:` con sfondo a rettangoli | 300 rettangoli, circa 1,1 KB stimati: 17,8 dB |
| Pagina `data:` con sfondo WebP | 1.172 byte: 18,5 dB |
| **Pagina `data:` con sfondo AV1** | **770 byte: 19,0 dB per la sola immagine. Scelto** |

## Come funziona
1. I dati sono un unico numero in cifre decimali: la modalità numerica del QR è efficiente al 99,7%.
2. Un decodificatore aritmetico adattivo di circa 300 caratteri ne ricava il codice e gli sprite. Ciò che resta è l'immagine AV1, decodificata dal browser.
3. La strada e le finestre accese sono generate dal codice. Se il browser rifiuta l'immagine si gioca lo stesso, davanti a una città grigia con le finestre accese.
4. La musica è trascritta da `song.mp3` (126 BPM, Fa maggiore) e sintetizzata all'avvio: 55,275 s in ciclo, come l'originale.

## Ottimizzazioni principali
| Intervento | Effetto |
|---|---|
| Tolto `with(Math)`, audio a 24 kHz | caricamento da 10 s a 0,6 s (sul PC) |
| Passo di apprendimento decrescente nel compressore | circa -43 byte |
| Contenitore AVIF ridotto al minimo accettato da Firefox | circa 123 byte in tutto |
| Nomi delle variabili scelti dal compressore (`strumenti/nomi.mjs`) e parentesi inutili tolte | circa -26 byte |
| Sfondo da 1.036 a 770 byte | -0,4 dB; lo spazio è andato a insegne e finestre |
| Maschera scelta in base alla leggibilità | OpenCV passa da "non letto" a "identico" |

## Prove eseguite
| Prova | Esito |
|---|---|
| Rilettura del PNG con ZXing, ZBar, OpenCV | identico 3/3 |
| Rilettura del PDF a 200 dpi (ZXing) | identico |
| Foto simulate (inclinazione, sfocatura, rumore, ombre), 3-6 pixel per modulo | ZXing 48/48, ZBar 5/48 |
| Gioco avviato dal solo testo riletto, senza rete, in Edge 159 che simula lo schermo di un telefono | 18/18 (`qr/collaudo.json`) |
| Avvio e 100 ripartenze in Edge 159 e in Firefox 162, sul computer | 5 avvii su 5 e 100 su 100 in entrambi |
| Telefono vero, Galaxy A56, con un QR di prova che ha le stesse correzioni | funziona con Firefox ed Edge; Chrome fa partire una ricerca |
| Musica: scarto medio degli attacchi / somiglianza armonica / volume medio | 5 ms / 0,88 su 1 / 0,179 contro 0,178 |
| Due build consecutive | file identici |

**Non provato:** questa versione su un telefono vero, scansione di un foglio stampato, iPhone, Samsung Browser. ZBar è debole con le foto inclinate: meglio la fotocamera del telefono che un'app basata su ZBar.

## Stranezze dell'originale conservate
- **I missili non colpiscono mai.** `ouch()` usa la larghezza della moto (100) al posto dell'altezza: servirebbe `y-5 < moto < y-15`, impossibile.
- La moto può uscire dallo schermo a sinistra, a destra e in alto.
- La strada scatta indietro ogni 120 pixel.
- Alla caduta l'immagine si blocca e la musica continua.
- `tick(200)` non regola a 200 fps: ogni passo dura il lavoro del gioco più almeno 5 ms di attesa. Con pygame 2.1.2 sono da 105 a 109 passi al secondo, che scendono a circa 60 se Windows non rispetta il timer preciso. La replica ne fa sempre 107,5.

## Differenze dall'originale
- **Sfondo:** molto più sfocato. Si riconoscono composizione, colori e torri; si perdono dettagli, volti e scritte piccole. "softsys" e "DATA INC" sono riscritte con un carattere di sistema. Le finestre accese sono casuali e cambiano a ogni avvio.
- **Strada:** stessa luminosità, grana un po' più leggera e granelli diversi. La riga gialla è regolare e mancano due trattini bianchi.
- **Sprite:** forma originale con bordi netti, senza semitrasparenze; colori della torta arrotondati: entro 11 livelli su 255, tranne 13 pixel che arrivano a 86.
- **Missili:** nella prima partita identici; dopo una ripartenza sono in ritardo di un passo, cioè di 3 pixel.
- **Musica:** risintetizzata in mono. Stesse note, stesso tempo e stessa struttura, timbri simili ma non uguali. Manca il breve passaggio di tre note a metà. Quasi tutti i colpi di batteria superano per un istante il volume massimo.
- **Avvio della musica:** al primo tocco, perché i browser vietano l'audio automatico.
- **Aggiunte per il telefono:** guida col dito, tocco al posto di SPAZIO, schermo intero e in orizzontale dove il browser lo permette. Altrove la scena si adatta allo schermo senza deformarsi. Il titolo è sopra il gioco invece che nella barra della finestra.
- **Tenendo premuto SPAZIO** mentre si cade si riparte subito; nell'originale bisognava premerlo di nuovo.

## Rigenerare anche le risorse
`strumenti/riferimenti-pygame.py` (Python 3.10, pygame 2.1.2) ricrea le immagini scalate. Poi `sfondo.py` con `src/sfondo.json` rifà lo sfondo identico (con un numero cerca invece la codifica migliore sotto quel limite), `foglio-sprite.py` e `ottimizza-sprite.mjs` producono i file in `src/`.
