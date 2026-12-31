# Stress test della versione di Claude

**Se domani rimanesse solo questo QR, potremmo ancora giocare? Sul computer sì, con Edge. Sul telefono, per ora, no.**

Qui ci sono tutte le prove fatte sul gioco consegnato, fallimenti compresi. Nessun file del gioco è stato cambiato: ogni rapporto riporta le impronte SHA-256 dei file provati. La procedura segue lo `STRESS.md` di ChatGPT, così i risultati si possono confrontare.

## In breve

| Prova | Claude | ChatGPT ¹ |
|---|---|---|
| Galaxy A56 con Firefox | ❌ non parte | giocabile |
| Galaxy A56 con Edge | ❌ non parte | giocabile |
| Galaxy A56 con Chrome | ❌ non parte | non giocabile |
| 120 letture simulate del QR | 94 esatte, 26 mancate, 0 errate | 91 esatte, 29 mancate, 0 errate |
| Avvio senza rete sul computer | Edge 5 su 5, ❌ Firefox 0 su 5 | riuscito in Edge e Firefox |
| 100 cadute e ripartenze | Edge 100 su 100, ❌ Firefox 0 | 100 su 100 in ciascun browser |
| 6.000 passi contro l'originale | moto, strada e torta identiche, ❌ missili in ritardo di 1 o 2 passi | nessuna divergenza |
| Ciclo musicale | 55,275 s, come l'originale | 15,238 s |
| Spazio nel QR | 23.570 bit su 23.648 | 23.588 bit su 23.648 |

<sub>¹ Dati dal suo `chatgpt/STRESS.md`, commit `71a51fb`. Le prove sull'A56 le ha fatte una persona, con entrambe le versioni sullo stesso telefono.</sub>

## I fallimenti

### 1. Sul telefono la scena non compare

In una prova sull'A56 il tocco ha avviato la musica e girato lo schermo, ma il gioco non è mai apparso. In Firefox sul computer succede la stessa cosa, e lì la causa si vede: **il gioco aspetta l'immagine dello sfondo prima di partire, e Firefox la rifiuta**.

L'errore è mio. Per risparmiare 8 byte avevo tolto dal file la scatola `mdat`, che racchiude i dati dell'immagine. Edge sul computer lo tollera, Firefox no.

- **Con la sola `mdat` aggiunta in prova**, Firefox sul computer supera tutto: 5 avvii su 5 e 100 ripartenze su 100.
- **La correzione entrerebbe nel QR** con 12 bit di margine. Non è stata applicata.
- **Per Edge su Android la causa è da confermare.** Sul computer Edge apre l'immagine senza problemi.

### 2. La guida indicava una strada che non funziona

Diceva di toccare **Condividi** e scegliere **Chrome**. L'avevo dedotto leggendo il codice di Chrome, senza provarlo su un telefono. Sull'A56 il gioco non si apre. Anche le istruzioni stampate nel PDF sono da rifare.

### 3. I missili sono in ritardo

Restano indietro di 3 pixel nella prima partita e di 6 dopo ogni ripartenza, cioè di 9 o 19 millesimi di secondo. Giocando non si nota, ma la loro posizione non coincide in nessuno dei passi confrontati.

### 4. La musica ha due difetti

In ogni frase la seconda nota non si ferma quando parte la terza, e per 0,24 secondi suonano insieme: riguarda 16 note su 80. Inoltre lo 0,27% dei campioni supera il volume massimo e viene tagliato.

## Lettura del QR

Letture esatte su 10, con lo [strumento di ChatGPT](stress/lettura.py) e le sue stesse 120 condizioni. Il lato indicato comprende il bordo bianco.

| Ripresa | 945 px | 756 px | 567 px | 378 px |
|---|---:|---:|---:|---:|
| Frontale | 10 | 10 | 10 | 3 |
| Inclinata | 10 | 10 | 10 | 3 |
| Obliqua | 10 | 10 | 8 | 0 |

**Le tre letture in più rispetto a ChatGPT non indicano un codice migliore.** La prova fissa il lato dell'immagine, e il mio bordo bianco è più stretto (4 moduli invece di 6), quindi i quadratini risultano più grandi del 2%. Con lo stesso bordo le letture esatte scendono a 91 e la tabella diventa identica alla sua. [Rapporto](stress/rapporti/lettura.json)

## Avvio, comandi e ripartenze

Il testo è letto dal PNG e aperto in un browser senza rete e con profilo vuoto. Le cadute sono vere: freccia giù fino a finire sotto la strada, in tempo reale.

| | Edge 159 | Firefox 162 | Firefox con `mdat` ² | WebKit 27.2 ³ |
|---|---|---|---|---|
| Avvii riusciti | 5 su 5 | ❌ 0 su 5 | 5 su 5 | 5 su 5 |
| Richieste esterne | 0 | 0 | 0 | 0 |
| Diagonale, dito, missile che attraversa la moto | sì | – | sì | sì |
| Ripartenze con SPAZIO | 50 su 50 | ❌ 0 | 50 su 50 | 50 su 50 |
| Ripartenze con un tocco | 50 su 50 | ❌ 0 | 50 su 50 | 50 su 50 |
| Avvii della musica in tutta la sessione | 1 | – | 1 | simulata |
| Rapporto | [edge](stress/rapporti/gioco-edge.json) | [firefox](stress/rapporti/gioco-firefox.json) | [diagnosi](stress/rapporti/gioco-firefox-diagnosi.json) | [diagnosi](stress/rapporti/gioco-webkit-diagnosi.json) |

<sub>² ³ Sono diagnosi e non contano nel confronto: la pagina di prova sostituisce il pezzo che blocca quel browser. In WebKit per Windows mancano `OffscreenCanvas`, le immagini AVIF e l'audio, quindi [il gioco consegnato non parte](stress/rapporti/gioco-webkit.json).</sub>

In Firefox, toccando lo schermo, la musica parte e la pagina va a schermo intero, ma la scena resta vuota. Anche il file da aprire con un doppio clic ha lo stesso problema.

## iPhone: che cosa cambia

**Non è stato provato su un iPhone vero.** Le differenze che contano sono queste:

| Differenza | Effetto su questo gioco |
|---|---|
| I browser dell'iPhone usano [quasi sempre WebKit](https://developer.apple.com/app-store/review/guidelines/), il motore di Safari | se non parte in Safari, di solito non basta cambiare browser |
| L'immagine passa dal lettore di Apple | se è severo come quello di Firefox, il gioco non parte |
| Serve iOS 16.4, per [`OffscreenCanvas`](https://github.com/mdn/browser-compat-data/blob/main/api/OffscreenCanvas.json) | con versioni precedenti il gioco non parte |
| [Lo schermo intero c'è solo su iPad](https://developer.mozilla.org/docs/Web/API/Element/requestFullscreen) | in orizzontale si vedono 348 righe su 400: mezza strada e mezza torta restano fuori. In verticale si vede tutto, più piccolo |
| [La levetta del silenzioso spegne la musica](https://bugs.webkit.org/show_bug.cgi?id=237322) del browser | il gioco va avanti senza suono |
| La [guida di Apple](https://support.apple.com/guide/iphone/scan-a-qr-code-iphe8bda8762/ios) spiega solo i codici che aprono un link | da verificare se la Fotocamera lascia copiare tutto il testo |

Sostituendo in prova i tre pezzi che mancano a WebKit per Windows, il resto del codice funziona anche su quel motore, con lo schermo di un iPhone 17: [orizzontale](stress/immagini/iphone-orizzontale.jpg), [verticale](stress/immagini/iphone-verticale.jpg).

### Prova su un telefono vero

Vale per tutte le versioni e per qualsiasi telefono. Leggi il QR, copia tutto il testo, incollalo nella barra degli indirizzi e tocca lo schermo. Annota modello, browser, app usata per leggere il codice e che cosa vedi:

| Che cosa vedi | Che cosa significa |
|---|---|
| Parte una ricerca | il browser non ha trattato il testo come un indirizzo |
| Pagina tutta bianca, senza titolo | il testo è incompleto: deve finire con `</script>` |
| Il titolo «Happy Birthday<3», ma nessuna scena | il gioco è arrivato intero, ma il browser ha rifiutato l'immagine |
| Città, moto e missili | funziona |

<sub>La seconda e la terza riga le ho riprodotte sul computer con questa versione.</sub>

## 6.000 passi contro l'originale

Il `main.py` del 2022 e il gioco letto dal QR ricevono gli stessi comandi e gli stessi numeri casuali. Si confronta il punto in cui ogni oggetto viene disegnato. Nel percorso ci sono 17 cadute, tasti opposti premuti insieme e uscite dallo schermo.

| Oggetto | Passi con posizione identica |
|---|---:|
| Moto, strada, sfondo, torta | 5.983 su 5.983 |
| Cadute | 17 su 17, negli stessi passi |
| Missili | ❌ 0 su 5.983: altezza sempre giusta, ma 3 o 6 pixel più indietro |

I 17 passi delle cadute sono esclusi dal confronto delle posizioni, perché lì l'originale mostra già la partita nuova. In 372 passi la moto e un missile si sovrappongono e, come nel 2022, non succede nulla. [Rapporto](stress/rapporti/parita.json)

## Grafica

![Sopra l'originale, sotto la replica, nello stesso istante di gioco](stress/immagini/confronto.webp)

| | Risultato |
|---|---|
| Moto | 13 pixel diversi su 3.253 |
| Missile | 3 pixel diversi su 1.267 |
| Torta | sagoma identica; in 13 pixel il colore si scosta di oltre 11 livelli su 255, fino a 86 |
| Città | 17,2 dB. Per confronto: tinta unita 13,2 dB, originale molto sfocato 18,3 dB |
| Strada | stesso colore e stessa linea gialla, grana più leggera (11,6 contro 15,1) |

I decibel misurano la vicinanza all'originale: più sono, meglio è. In parole semplici, la città conserva colori e volumi come una foto molto sfocata, ma perde palazzi, volti e scritte. Le finestre accese sono casuali e cambiano a ogni avvio. [Rapporto](stress/rapporti/fedelta.json)

## Musica

| | Originale | Replica |
|---|---|---|
| Durata del ciclo | 55,275 s | 55,275 s |
| Nota attesa come più forte | 78 su 80 | ❌ 64 su 80 |
| Nota attesa fra le due più forti | 80 su 80 | 80 su 80 |
| Volume medio | 0,178 | 0,181 |
| Canali | stereo, 44,1 kHz | mono, 24 kHz |

Gli attacchi delle note coincidono entro 5 millesimi di secondo. La somiglianza armonica è 0,88 su 1; alzando la replica di un semitono scende a 0,58, quindi la misura distingue davvero le note. Manca il breve passaggio a metà brano. [Rapporto](stress/rapporti/fedelta.json)

## Prestazioni

Misurate in Edge sul computer. Il rallentamento del processore imita un telefono più lento, ma non lo sostituisce.

| | Processore pieno | 4 volte più lento | 6 volte più lento |
|---|---:|---:|---:|
| Primo fotogramma, mediana | 0,6 s | 2,6 s | 4,3 s |
| Fotogrammi al secondo | 144 | 144 | 144 |
| Passi di gioco al secondo | 108 | 108 | 108 |

Fino al primo fotogramma lo schermo resta vuoto. La velocità del gioco non cambia fra schermi da 30 e da 144 Hz.

**Velocità dell'originale.** Il codice chiede 200 passi al secondo, ma ne fa 109 con pygame 2.1.2 quando Windows rispetta il timer preciso, e 61 quando non lo fa. La replica ne fa sempre 107,5. [Rapporto](stress/rapporti/prestazioni.json)

## Spazio e compressione

| Contenuto del QR | Byte |
|---|---:|
| Codice, musica e testata dell'immagine | 1.470 |
| Sfondo | 797 |
| Avvio e decodificatore | 346 |
| Moto, missile, torta | 317 |
| **Totale con le intestazioni del QR** | **2.946 su 2.956** |

L'originale occupa 9.592.719 byte: 3.255 volte tanto. Il QR si ricostruisce identico dai sorgenti.

- **Il compressore su misura conviene, ma di poco.** Codice e sagome occupano 2.084 byte, decodificatore compreso. Con DEFLATE sarebbero 2.349, senza contare il codice per aprirli.
- **AV1 è la scelta che rende di più.** A parità di qualità, lo sfondo in WebP peserebbe 1.560 byte invece di 772. È però anche quella che ha rotto la compatibilità.

[Rapporto](stress/rapporti/spazio.json)

## Compromessi

- **Città riconoscibile invece che nitida.** Più di un quarto dello spazio va allo sfondo originale, ridotto all'osso.
- **Canzone intera invece che timbri fedeli.** C'è tutta la durata, con suoni sintetizzati in mono.
- **Ogni byte pieno, nessun margine.** Restano 78 bit. Non c'è un piano di riserva se il browser rifiuta l'immagine: è la scelta sbagliata che ha causato il fallimento principale.
- **Testo più lungo.** Sono 6.569 caratteri, quasi tutti cifre: di più da copiare e incollare.

## Limiti di queste prove

- **Le letture sono simulate.** Non dicono quanto spesso riesce la scansione di un foglio vero.
- **I browser sono aperti da uno strumento automatico**, che carica direttamente l'indirizzo. Non si prova la barra degli indirizzi, ed è proprio lì che sul telefono le cose cambiano.
- **Della prova sull'A56 non conosco** versioni dei browser e app usata per leggere il codice.
- **Il gesto del dito che guida** è generato dalla pagina. Tasti e tocchi per ripartire passano invece dal browser.

## Rifare le prove

Dalla cartella `claude/`, con Python 3.13, Node, Microsoft Edge e i file del repository completo. Nessuno script modifica il gioco.

```
pip install zxing-cpp==3.2.3 opencv-python-headless==5.1.0.95 numpy==2.6.0 scipy==1.18.1 pillow==13.0.0 playwright==1.66.1 pygame-ce==2.5.9 miniaudio==1.73
python -m playwright install firefox webkit

python stress/lettura.py
python stress/gioco.py edge
python stress/gioco.py firefox
python stress/gioco.py firefox --diagnosi
python stress/gioco.py webkit
python stress/gioco.py webkit --diagnosi
python stress/parita.py
python stress/fedelta.py
python stress/spazio.py
python stress/prestazioni.py
```

Ogni comando dura al massimo un minuto e mezzo e scrive il suo rapporto in [`stress/rapporti/`](stress/rapporti). Lancia `prestazioni.py` da solo, altrimenti i tempi si allungano. `lettura.py` prende lo strumento di ChatGPT dal commit `b99282f`, quindi serve anche il branch `modello/chatgpt`. `spazio.py` scarica da internet un solo pacchetto, terser.

## Scheda

| | |
|---|---|
| Modello | Claude Opus 5.6, in Claude Code |
| Data delle prove | 31 dicembre 2026 |
| Testo provato | SHA-256 `c814a68467dcd4476060d16eb882303b5bf2de886ed3a198e89fffd2a1ff9583` |
| Interventi umani | la richiesta delle prove, la domanda sull'iPhone e la prova sul Galaxy A56 |
| Tempo e tentativi per creare il gioco | sconosciuti |
