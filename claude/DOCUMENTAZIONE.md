# Documentazione tecnica

## Risultato: funziona sul computer con Edge, non ancora sul telefono
**Rettifica del 31 dicembre 2026.** Qui c'era scritto che dal telefono il gioco si apriva con Condividi > Chrome. Era una deduzione dal codice di Chrome, mai provata. Su un Galaxy A56 il gioco non parte così, e nemmeno incollando il testo in Firefox o in Edge. Un QR di prova corretto invece funziona in entrambi. Cause e prove sono in [STRESS.md](STRESS.md).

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
| Codice, musica compresa: 2.422 caratteri + testata dell'immagine | 1.470 |
| Sprite (moto, missile, torta) | 317 |
| Sfondo AV1 (772) + coda del contenitore (25) | 797 |
| **Totale con le intestazioni del QR** | **2.946 su 2.956 (99,67%)** |

- QR versione 40 (177x177 moduli), correzione L, maschera 2, segmenti byte + numerico + byte
- 6.569 caratteri, SHA-256 `c814a68467dcd4476060d16eb882303b5bf2de886ed3a198e89fffd2a1ff9583`
- Stampa consigliata: 17 cm (0,92 mm per modulo). Nessuna misura è stata provata su carta.

## Approcci confrontati
| Approccio | Esito |
|---|---|
| Programma eseguibile o Python nel QR | richiede un interprete o un'installazione |
| Pagina `data:` con sfondo a rettangoli | 300 rettangoli, circa 1,1 KB stimati: 17,8 dB |
| Pagina `data:` con sfondo WebP | 1.172 byte: 18,5 dB |
| **Pagina `data:` con sfondo AV1** | **772 byte: 19,0 dB per la sola immagine. Scelto** |

## Come funziona
1. I dati sono un unico numero in cifre decimali: la modalità numerica del QR è efficiente al 99,7%.
2. Un decodificatore aritmetico adattivo di circa 300 caratteri ne ricava il codice e gli sprite. Ciò che resta è l'immagine AV1, decodificata dal browser.
3. La strada e le finestre accese sono generate dal codice.
4. La musica è trascritta da `song.mp3` (126 BPM, Fa maggiore) e sintetizzata all'avvio: 55,275 s in ciclo, come l'originale.

## Ottimizzazioni principali
| Intervento | Effetto |
|---|---|
| Tolto `with(Math)`, audio a 24 kHz | caricamento da 10 s a 0,6 s (sul PC) |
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
| Gioco avviato dal solo testo riletto, senza rete, in Edge 159 che simula lo schermo di un telefono | 18/18 (`qr/collaudo.json`) |
| Avvio in Firefox 162 sul computer | **non parte**: rifiuta l'immagine dello sfondo |
| Telefono vero, Galaxy A56, con Chrome, Firefox ed Edge | **non parte** |
| Musica, fra i secondi 4 e 48: scarto ritmico / somiglianza melodica / volume medio | 0 ms / 0,87 su 1 / 0,193 contro 0,195 |
| Due build consecutive | file identici |

**Non provato:** scansione di un foglio stampato, iPhone, Samsung Browser. ZBar è debole con le foto inclinate: meglio la fotocamera del telefono che un'app basata su ZBar.

## Stranezze dell'originale conservate
- **I missili non colpiscono mai.** `ouch()` usa la larghezza della moto (100) al posto dell'altezza: servirebbe `y-5 < moto < y-15`, impossibile.
- La moto può uscire dallo schermo a sinistra, a destra e in alto.
- La strada scatta indietro ogni 120 pixel.
- Alla caduta l'immagine si blocca e la musica continua.
- `tick(200)` non regola a 200 fps: ogni passo dura il lavoro del gioco più almeno 5 ms di attesa. Con pygame 2.1.2 sono circa 109 passi al secondo, che scendono a circa 60 se Windows non rispetta il timer preciso. La replica ne fa sempre 107,5.

## Differenze dall'originale
- **Sfondo:** molto più sfocato. Si riconoscono composizione, colori e torri; si perdono dettagli, volti e scritte piccole. "softsys" e "DATA INC" sono riscritte con un carattere di sistema. Le finestre accese sono casuali e cambiano a ogni avvio.
- **Strada:** stessa luminosità, grana un po' più leggera e granelli diversi. La riga gialla è regolare e mancano due trattini bianchi.
- **Sprite:** forma originale con bordi netti, senza semitrasparenze; colori della torta arrotondati: entro 11 livelli su 255, tranne 13 pixel che arrivano a 86.
- **Missili:** in ritardo di uno o due passi, cioè di 3 o 6 pixel.
- **Musica:** risintetizzata in mono. Stesse note, stesso tempo e stessa struttura, timbri simili ma non uguali. Manca il breve passaggio di tre note a metà. In 16 frasi su 24 la seconda nota copre l'inizio della terza, e quasi tutti i colpi di batteria superano per un istante il volume massimo.
- **Avvio della musica:** al primo tocco, perché i browser vietano l'audio automatico.
- **Aggiunte per il telefono:** guida col dito, tocco al posto di SPAZIO, schermo intero. Senza schermo intero, chi trascina il dito sotto la scena perde il controllo della moto. Il titolo è sopra il gioco invece che nella barra della finestra.
- **Tenendo premuto SPAZIO** mentre si cade si riparte subito; nell'originale bisognava premerlo di nuovo.

## Rigenerare anche le risorse
`strumenti/riferimenti-pygame.py` (Python 3.10, pygame 2.1.2) ricrea le immagini scalate. Poi `sfondo.py` con limite 775, `foglio-sprite.py` e `ottimizza-sprite.mjs` producono i file in `src/`.
