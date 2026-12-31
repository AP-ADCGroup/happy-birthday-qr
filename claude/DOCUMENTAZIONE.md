# Documentazione tecnica

## Risultato: il telefono legge il QR, il browser apre il testo
Nel QR c'è un indirizzo `data:`, cioè una pagina intera scritta dentro l'indirizzo stesso. Nessuna fotocamera la apre da sola: serve un passaggio in mezzo.

| Dove | Passaggio | Che cosa è stato provato davvero |
|---|---|---|
| iPhone | un comando di tre azioni in Comandi Rapidi, che legge il QR e apre l'indirizzo in Safari | su un iPhone 11 funziona con il QR di ChatGPT; con questo non è ancora stato provato |
| Android | copiare il testo e incollarlo in Firefox o in Edge | su un Galaxy A56 funziona con un QR di prova che ha le stesse correzioni; con questo non è ancora stato provato |
| Computer | il testo aperto da uno strumento automatico | parte in Edge, in Firefox e in WebKit, il motore di Safari; non ho provato a incollarlo a mano |

**Rettifica del 31 dicembre 2026.** Qui c'era scritto di usare Condividi > Chrome. Era una deduzione dal codice di Chrome, mai provata, ed era sbagliata. Inoltre la prima versione sul telefono non partiva con nessun browser, e la seconda su iPhone faceva partire una ricerca. Cause, prove e correzioni sono in [STRESS.md](STRESS.md).

L'avvio immediato dalla fotocamera, senza copiare niente, l'avevo cercato e non è possibile:

| Strada verso l'avvio diretto | Esito | Come lo so |
|---|---|---|
| Aprire `data:` dalla fotocamera | nessuna app lo gestisce ("No activities found") | interrogazione di un telefono Samsung vero, Android 17 |
| `googlechrome://navigate?url=` | accetta solo http/https | codice sorgente di Chrome 159 |
| Fotocamera dell'iPhone, testo fino a 4.000 caratteri | lo riconosce come indirizzo e lo rifiuta: "Nessun dato utilizzabile" | codice di iOS 17.7, 26.6.2 e 27.3.1, e segnalazioni pubbliche |
| Fotocamera dell'iPhone, testo più lungo | lo tratta come testo: si può copiare, e la scritta gialla lo cerca sul web | stesso codice; la ricerca è quella vista sull'iPhone 11 |
| Link interni di Samsung Browser | nel percorso analizzato rifiuta `data:` di proposito | analisi pubblica (blog.voorivex.team, CVE-2025-58485); non provato |

Nel codice di Chrome 159 il testo condiviso è trattato come se fosse scritto nella barra degli indirizzi, e `data:` è ammesso (`IntentHandler.java`, `url_util.cc`). Sull'A56 però Chrome fa partire una ricerca anche con un indirizzo di 17 caratteri. Il testo contiene di proposito una `@`, perché la fotocamera Samsung lo tratti come testo da copiare (codice dell'app 17.0.00.43).

### Perché il testo è scritto così
| Regola | Motivo |
|---|---|
| Comincia con `data:`, senza spazi | l'azione "Apri URL" di Comandi Rapidi, usata da sola, rifiuta un testo con uno spazio davanti |
| Solo caratteri ammessi negli indirizzi (`<` e `>` diventano `%3C` e `%3E`) | nessuna app deve correggerlo: iOS di solito lo fa, ma non in tutti i passaggi e non in tutte le versioni. Prima i caratteri non ammessi erano 37 |
| Nessun punto | iOS cerca nomi di siti dentro il testo: `k.map` poteva sembrarne uno |
| Più di 4.000 caratteri | sotto quella soglia la Fotocamera dell'iPhone non permette nemmeno di copiarlo |
| Una `@` | serve alla fotocamera Samsung |

Le regole su iPhone vengono dal codice di iOS, letto e non eseguito. `build.mjs` si ferma se il testo ne viola una.

## Misure
| Originale del 2022: Python e Pygame, 7 file | Byte |
|---|---|
| sfondo.png / street.png / moto2.png | 7.646.394 / 114.160 / 36.893 |
| cake.png / obstacle.png | 18.930 / 3.625 |
| song.mp3 / main.py | 1.768.803 / 3.914 |
| **Totale** | **9.592.719** |

| Nel QR | Byte |
|---|---|
| Pagina e decodificatore: 150 caratteri in chiaro + 275 scritti nelle cifre | 375 |
| Codice, musica compresa: 2.589 caratteri + testata dell'immagine | 1.568 |
| Sprite (moto, missile, torta) | 317 |
| Sfondo AV1 (615) + coda del contenitore (34) | 649 |
| **Totale con le intestazioni del QR** | **2.927 su 2.956 (99%)** |

- QR versione 40 (177x177 moduli), correzione L, maschera 2, segmenti byte + numerico + byte
- 6.796 caratteri, SHA-256 `e661fffb4db92eb0f69fd87ba610715aba84220045556373ab1ba1e1456145db`
- Stampa consigliata: 17 cm (0,92 mm per modulo). Nessuna misura è stata provata su carta.

## Approcci confrontati
| Approccio | Esito |
|---|---|
| Programma eseguibile o Python nel QR | richiede un interprete o un'installazione |
| Pagina `data:` con sfondo a rettangoli | 300 rettangoli, circa 1,1 KB stimati: 17,8 dB |
| Pagina `data:` con sfondo WebP | 1.172 byte: 18,5 dB |
| **Pagina `data:` con sfondo AV1** | **615 byte: 18,7 dB per la sola immagine. Scelto** |

## Come funziona
1. I dati sono un unico numero in cifre decimali: la modalità numerica del QR è efficiente al 99,7%.
2. L'unico codice in chiaro sono 150 caratteri: ricavano dalle cifre il decodificatore e lo avviano.
3. Il decodificatore aritmetico adattivo, 275 caratteri, ricava il codice e gli sprite. Ciò che resta è l'immagine AV1, decodificata dal browser.
4. La strada e le finestre accese sono generate dal codice. Se il browser rifiuta l'immagine si gioca lo stesso, davanti a una sfumatura blu con le finestre accese.
5. La musica è trascritta da `song.mp3` (126 BPM, Fa maggiore) e sintetizzata all'avvio: 55,275 s in ciclo, come l'originale. Se il browser non ha l'audio, si gioca senza.

## Ottimizzazioni principali
| Intervento | Effetto |
|---|---|
| Tolto `with(Math)`, audio a 24 kHz | caricamento da 10 s a 0,6 s (sul PC) |
| Passo di apprendimento decrescente nel compressore | circa -43 byte |
| Contenitore AVIF ridotto al minimo | circa 143 byte in tutto, con le parti che la norma chiede: il lettore di Apple non si può provare qui |
| Nomi delle variabili scelti dal compressore (`strumenti/nomi.mjs`) e parentesi inutili tolte | circa -26 byte |
| Sfondo da 1.036 a 615 byte | -0,7 dB; lo spazio è andato a insegne, finestre e compatibilità con iPhone |
| Decodificatore scritto nelle cifre, in base 94 | in chiaro non resta nessun carattere vietato negli indirizzi; scriverli uno per uno nella forma `%xx` sarebbe costato 45 byte in più |
| Maschera scelta in base alla leggibilità | OpenCV passa da "non letto" a "identico" |

## Prove eseguite
| Prova | Esito |
|---|---|
| Rilettura del PNG con ZXing, ZBar, OpenCV | identico 3/3 |
| Rilettura del PDF a 200 dpi (ZXing) | identico |
| Foto simulate (inclinazione, sfocatura, rumore, ombre), 3-6 pixel per modulo | ZXing 48/48, ZBar 3/48 |
| Gioco avviato dal solo testo riletto, senza rete, in Edge 159 che simula lo schermo di un telefono | 18/18 (`qr/collaudo.json`) |
| Avvio e 100 ripartenze in Edge 159, Firefox 162 e WebKit 27.2, sul computer | 5 avvii su 5 e 100 su 100 in ciascuno; WebKit per Windows non ha né audio né AVIF, quindi lì si gioca senza musica e davanti alla sfumatura |
| Testo in quattro forme: com'è, con uno spazio davanti, riletto da una ricerca, con `<` e `>` in chiaro | parte sempre, nei tre browser |
| Testo valido come indirizzo secondo la norma RFC 3986 | sì, senza correzioni |
| Telefono vero, Galaxy A56, con un QR di prova che ha le stesse correzioni | funziona con Firefox ed Edge; Chrome fa partire una ricerca |
| Telefono vero, iPhone 11, con la versione precedente | parte una ricerca, sia con Safari sia con Chrome |
| Musica: scarto medio degli attacchi / somiglianza armonica / volume medio | 5 ms / 0,88 su 1 / 0,179 contro 0,178 |
| Due build consecutive | file identici |

**Non provato:** questa versione su un telefono vero, né iPhone né Android; scansione di un foglio stampato; Samsung Browser. ZBar è debole con le foto inclinate: meglio la fotocamera del telefono che un'app basata su ZBar.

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
- **Aggiunte per il telefono:** guida col dito, tocco al posto di SPAZIO, schermo intero e in orizzontale dove il browser lo permette. Altrove, come su iPhone, la scena si adatta allo schermo senza deformarsi, e una pressione lunga non fa comparire la lente di selezione del testo. Il titolo è sopra il gioco invece che nella barra della finestra.
- **Tenendo premuto SPAZIO** mentre si cade si riparte subito; nell'originale bisognava premerlo di nuovo.

## Rigenerare anche le risorse
`strumenti/riferimenti-pygame.py` (Python 3.10, pygame 2.1.2) ricrea le immagini scalate. Poi `sfondo.py` con `src/sfondo.json` rifà lo sfondo identico (con un numero cerca invece la codifica migliore sotto quel limite), `foglio-sprite.py` e `ottimizza-sprite.mjs` producono i file in `src/`. `confronto.py` e `mappa-colori.py` rifanno le immagini di confronto e la mappa dello spazio.
