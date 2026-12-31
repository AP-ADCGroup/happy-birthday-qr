# Stress test della versione di Claude

**Se domani rimanesse solo questo QR, potremmo ancora giocare? Sul telefono, per ora, no. Una versione di prova corretta, però, funziona.**

Qui ci sono le prove fatte sul gioco consegnato, fallimenti compresi. Nessun file del gioco è stato cambiato: ogni rapporto riporta le impronte SHA-256 dei file provati. La procedura segue lo `STRESS.md` di ChatGPT, così i risultati si possono confrontare.

## In breve

| Prova | Claude | ChatGPT ¹ |
|---|---|---|
| Galaxy A56 con Firefox | ❌ non parte | giocabile |
| Galaxy A56 con Edge | ❌ non parte | giocabile |
| Galaxy A56 con Chrome | ❌ non si apre | non si apre: parte una ricerca |
| 120 letture simulate del QR | 94 esatte, 26 mancate, 0 errate | 91 esatte, 29 mancate, 0 errate |
| Avvio senza rete sul computer | Edge 5 su 5, ❌ Firefox 0 su 5 | riuscito in Edge e Firefox |
| 100 cadute e ripartenze ² | Edge 100 su 100, ❌ Firefox 0 | 100 su 100 in ciascun browser |
| 6.000 passi contro l'originale ³ | moto, strada e torta identiche, ❌ missili in ritardo di 1 o 2 passi | nessuna divergenza nelle posizioni verificate |
| Ciclo musicale | 55,275 s, come l'originale | 15,238 s |
| Spazio nel QR | 23.570 bit su 23.648 | 23.588 bit su 23.648 |

<sub>¹ Dal suo `chatgpt/STRESS.md`, branch `modello/chatgpt`, commit `5f51417`. Le prove sull'A56 le ha fatte una persona con lo stesso telefono: ha inquadrato il codice, copiato il testo e incollato il testo nella barra degli indirizzi.<br>
² Le mie sono in tempo reale, le sue in tempo simulato.<br>
³ Un passo è un aggiornamento del gioco e dura 9,3 millesimi di secondo.</sub>

## I fallimenti

### 1. Sul telefono la scena non compare

In una prova sull'A56, con un browser non annotato, il tocco ha avviato la musica e girato lo schermo, ma il gioco non è mai apparso. In Firefox sul computer succede la stessa cosa, e lì la causa si vede: **il gioco aspetta l'immagine dello sfondo prima di partire, e Firefox la rifiuta**.

Gli errori sono due, e sono miei:

- **Immagine accorciata troppo.** Per risparmiare 8 byte avevo tolto la scatola `mdat`, che racchiude i dati dell'immagine. Edge sul computer lo tollera, Firefox no.
- **Nessun piano di riserva.** Se il browser rifiuta l'immagine, la partita non comincia mai.

**La correzione è verificata sul telefono.** Un [QR di prova](stress/versione-di-prova/QR-di-prova.png) che rimedia a entrambi funziona sull'A56 con Firefox e con Edge, e gira da solo lo schermo in orizzontale. Sul computer parte anche quando gli faccio rifiutare l'immagine apposta. Non sostituisce ancora la versione consegnata: per fare posto ha un'insegna in meno. [Rapporto](stress/rapporti/correzione.json)

### 2. La guida indicava una strada che non funziona

Diceva di toccare **Condividi** e scegliere **Chrome**. L'avevo dedotto leggendo il codice di Chrome, senza provarlo su un telefono. Sull'A56 Chrome fa partire una ricerca perfino con un indirizzo di 17 caratteri, `data:text/html,OK`: lì non può aprirsi nessuna versione fatta così.

La strada giusta è copiare il testo e incollarlo nella barra degli indirizzi di Firefox o di Edge. Anche le istruzioni stampate nel PDF sono da rifare.

### 3. I missili sono in ritardo

Restano indietro di 3 pixel nella prima partita e di 6 dopo ogni ripartenza, cioè di 9 o 19 millesimi di secondo. Giocando non si nota, ma la loro posizione non coincide in nessuno dei passi confrontati.

### 4. La musica ha due difetti

- **Note sovrapposte.** In 16 frasi su 24 la seconda nota non si ferma quando parte la terza, e per 0,24 secondi suonano insieme.
- **Batteria tagliata.** Tutti i 50 colpi di rullante e circa 40 colpi di cassa su 51 superano per un istante il volume massimo. È lo 0,27% dei campioni; nell'originale non succede mai.

### 5. Il dito fuori dalla scena perde il controllo

Senza schermo intero, per esempio su iPhone, sotto la scena resta una zona vuota. Chi trascina il dito lì fa partire la moto, ma quando lo alza la moto continua da sola fino al tocco successivo. L'ho misurato in Edge con lo schermo di un telefono.

## Lettura del QR

Letture esatte su 10. [Uno script](stress/lettura.py) usa lo strumento di ChatGPT, senza modifiche, nelle sue stesse 120 condizioni. Il lato indicato comprende il bordo bianco.

| Ripresa | 945 px | 756 px | 567 px | 378 px |
|---|---:|---:|---:|---:|
| Frontale | 10 | 10 | 10 | 3 |
| Inclinata | 10 | 10 | 10 | 3 |
| Obliqua | 10 | 10 | 8 | 0 |

**Le tre letture in più rispetto a ChatGPT non indicano un codice migliore.** La prova fissa il lato dell'immagine, e il mio bordo bianco è più stretto (4 moduli invece di 6), quindi i quadratini risultano più grandi del 2%. Con lo stesso bordo le letture esatte scendono a 91 e la tabella diventa identica alla sua. [Rapporto](stress/rapporti/lettura.json)

Conta anche l'app che legge: in una [prova precedente](DOCUMENTAZIONE.md#prove-eseguite) il lettore ZBar aveva riconosciuto solo 5 foto simulate su 48.

## Avvio, comandi e ripartenze

Il testo è letto dal PNG e aperto in un browser senza rete e con profilo vuoto. Le cadute sono vere: freccia giù fino a finire sotto la strada, in tempo reale.

| | Edge 159 | Firefox 162 | Firefox con la `mdat` ⁴ | WebKit 27.2 con tre pezzi sostituiti ⁴ |
|---|---|---|---|---|
| Avvii riusciti, con la scena visibile | 5 su 5 | ❌ 0 su 5 | 5 su 5 | 5 su 5 |
| Richieste esterne | 0 | 0 | 0 | 0 |
| Diagonale e missile che attraversa la moto | sì | – | sì | sì |
| Ripartenze con SPAZIO | 50 su 50 | ❌ 0 | 50 su 50 | 50 su 50 |
| Ripartenze con un tocco | 50 su 50 | ❌ 0 | 50 su 50 | 50 su 50 |
| La musica si sente e parte una volta sola | sì | – | sì | non provata |
| Rapporto | [edge](stress/rapporti/gioco-edge.json) | [firefox](stress/rapporti/gioco-firefox.json) | [diagnosi](stress/rapporti/gioco-firefox-diagnosi.json) | [diagnosi](stress/rapporti/gioco-webkit-diagnosi.json) |

<sub>⁴ Sono diagnosi e non contano nel confronto: la pagina di prova sostituisce ciò che blocca quel browser. A WebKit per Windows mancano `OffscreenCanvas`, le immagini AVIF e l'audio; il gioco consegnato lì [non parte, 0 avvii su 5](stress/rapporti/gioco-webkit.json).</sub>

Anche il file da aprire sul computer con un doppio clic parte in Edge e non in Firefox (controllato a parte, senza rapporto).

## iPhone: che cosa cambia

**Non è stato provato su un iPhone vero.** Queste sono le differenze che conosco:

| Differenza | Effetto su questo gioco |
|---|---|
| Safari deve aprire un indirizzo `data:` incollato nella barra | da verificare: Chrome su Android, per esempio, fa partire una ricerca |
| I browser dell'iPhone usano [quasi sempre WebKit](https://developer.apple.com/app-store/review/guidelines/), il motore di Safari | se non parte in Safari, di solito non basta cambiare browser |
| L'immagine passa dal lettore di Apple | se è severo come quello di Firefox, la versione consegnata non parte |
| Serve iOS 16.4, per [`OffscreenCanvas`](https://github.com/mdn/browser-compat-data/blob/main/api/OffscreenCanvas.json) | con versioni precedenti il gioco non parte |
| [Lo schermo intero c'è solo su iPad](https://developer.mozilla.org/docs/Web/API/Element/requestFullscreen) | in orizzontale si vedono 348 righe su 400: mezza strada e mezza torta restano fuori. In verticale si vede tutto, più piccolo |
| In modalità silenziosa l'iPhone [spegne i suoni generati dal codice](https://bugs.webkit.org/show_bug.cgi?id=237322) | il gioco va avanti senza musica |

Sostituendo in prova i tre pezzi che mancano a WebKit per Windows, il resto del codice funziona anche su quel motore, con lo schermo di un iPhone 17: [orizzontale](stress/immagini/iphone-orizzontale.jpg), [verticale](stress/immagini/iphone-verticale.jpg).

### Prova su un telefono vero

1. Inquadra il QR e copia tutto il testo.
2. Incollalo nella barra degli indirizzi e premi Vai.
3. Aspetta 10 secondi, guarda lo schermo, poi toccalo.

Annota modello, browser, app usata per leggere il codice e che cosa vedi. La procedura vale per tutte le versioni; le righe sulla pagina bianca e sul titolo valgono per questa.

| Che cosa vedi | Che cosa significa |
|---|---|
| Parte una ricerca | il browser non apre questo tipo di indirizzo |
| Pagina tutta bianca, senza titolo | il testo è incompleto o alterato: sono 6.569 caratteri e finisce con `</script>` |
| C'è il titolo; toccando parte la musica, ma la scena manca | il browser ha rifiutato l'immagine |
| C'è il titolo; toccando non parte nemmeno la musica | al browser manca una funzione |
| Città, moto e missili | funziona |

## 6.000 passi contro l'originale

Il `main.py` del 2022 e il gioco letto dal QR ricevono gli stessi comandi e gli stessi numeri casuali. Si confronta il punto in cui ogni oggetto viene disegnato. Nel percorso ci sono 17 cadute, tasti opposti premuti insieme e uscite dallo schermo.

| Oggetto | Passi con posizione identica |
|---|---:|
| Moto, strada, sfondo, torta | 5.983 su 5.983 |
| Cadute | 17 su 17, negli stessi passi |
| Missili | ❌ 0 su 5.983: altezza sempre giusta, ma 3 o 6 pixel più indietro |

I 17 passi delle cadute sono esclusi dal confronto delle posizioni, perché lì l'originale mostra già la partita nuova. [Rapporto](stress/rapporti/parita.json)

**I missili non colpiscono mai, come nel 2022.** In 372 passi la moto e un missile si sovrappongono e non succede nulla, in nessuna delle due versioni. Il codice originale controlla l'urto usando la larghezza della moto al posto dell'altezza, e così la condizione non può mai avverarsi.

## Grafica

![Sopra l'originale, sotto la replica, nello stesso istante di gioco](stress/immagini/confronto.webp)

| | Risultato |
|---|---|
| Moto | 13 pixel di sagoma diversi su 3.253 |
| Missile | 3 pixel di sagoma diversi su 1.267 |
| Torta | sagoma identica; in 13 pixel il colore si scosta di oltre 11 livelli su 255, fino a 86 |
| Città | 17,3 dB. Per confronto: tinta unita 13,2 dB, originale molto sfocato 18,3 dB |
| Strada | stesso colore; linea gialla nello stesso punto ma più regolare, senza due trattini bianchi; grana più leggera (11,5 contro 15,1) |

I decibel misurano la vicinanza all'originale: più sono, meglio è. In parole semplici, la città conserva colori e volumi come una foto molto sfocata, ma perde palazzi, volti e scritte piccole. I bordi sfumati delle sagome diventano netti. Le finestre accese sono casuali e cambiano a ogni avvio. [Rapporto](stress/rapporti/fedelta.json)

## Musica

| | Originale | Replica |
|---|---|---|
| Durata del ciclo | 55,275 s | 55,275 s |
| La nota giusta è la più forte | 78 su 80 | ❌ 64 su 80 |
| La nota giusta è fra le due più forti | 80 su 80 | 80 su 80 |
| Volume medio | 0,178 | 0,181 |
| Canali | stereo, 44,1 kHz | mono, 24 kHz |

In media gli attacchi delle note sono sfasati di 5 millesimi di secondo. La somiglianza armonica è 0,88 su 1; alzando la replica di un semitono scende a 0,58, quindi la misura distingue davvero le note. Manca il breve passaggio a metà brano. [Rapporto](stress/rapporti/fedelta.json)

## Prestazioni

Misurate in Edge sul computer. Il rallentamento del processore imita un telefono più lento, ma non lo sostituisce.

| | Processore pieno | 4 volte più lento | 6 volte più lento |
|---|---:|---:|---:|
| Primo fotogramma, mediana | 0,6 s | 2,6 s | 4,3 s |
| Fotogrammi al secondo, su uno schermo a 144 Hz | 144 | 144 | 144 |
| Passi di gioco al secondo | 108 | 108 | 108 |

- **Fino al primo fotogramma lo schermo resta vuoto.**
- **La velocità non dipende dallo schermo:** è la stessa da 30 a 144 Hz.
- **Dopo un'ora in secondo piano**, simulata, il gioco si ferma circa un secondo per recuperare.
- **L'originale chiede 200 passi al secondo**, ma ne fa 109 con pygame 2.1.2 quando Windows rispetta il timer preciso, e circa 60 quando non lo fa. La replica ne fa sempre 107,5.

[Rapporto](stress/rapporti/prestazioni.json)

## Spazio e compressione

| Contenuto del QR | Byte |
|---|---:|
| Codice, musica e testata dell'immagine | 1.470 |
| Sfondo | 797 |
| Avvio e decodificatore | 346 |
| Moto, missile, torta | 317 |
| **Totale con le intestazioni del QR** | **2.946 su 2.956** |

L'originale occupa 9.592.719 byte: 3.256 volte tanto. Il QR si ricostruisce identico dai sorgenti.

- **Il compressore su misura conviene di pochissimo.** Codice e sagome occupano 2.084 byte, decodificatore compreso. Con DEFLATE sarebbero 2.124, senza contare il codice per aprirli.
- **AV1 rende molto.** A parità di qualità, lo sfondo in WebP peserebbe circa 1.450 byte invece di 887, contenitore compreso. A rompere la compatibilità non è stato AV1, ma il contenitore accorciato troppo.

[Rapporto](stress/rapporti/spazio.json)

## Compromessi

- **Città riconoscibile invece che nitida.** Più di un quarto dello spazio va allo sfondo originale, ridotto all'osso.
- **Canzone intera invece che timbri fedeli.** C'è tutta la durata, con suoni sintetizzati in mono.
- **Quasi ogni byte pieno.** Restano 78 bit, che sarebbero bastati per la `mdat`. È il risparmio sbagliato dietro al fallimento principale.
- **Testo più lungo.** Sono 6.569 caratteri, quasi tutti cifre: di più da copiare e incollare.

## Limiti di queste prove

- **Le letture sono simulate.** Non dicono quanto spesso riesce la scansione di un foglio vero.
- **I browser sono aperti da uno strumento automatico**, che carica direttamente l'indirizzo. Sul computer non ho provato a incollarlo a mano.
- **Della prova sull'A56 non conosco** le versioni dei browser, né se in Edge la città era a colori. Non so quindi quale delle due correzioni sia servita lì.
- **Il tocco è vero solo in Edge.** In Firefox e WebKit il gesto che guida la moto è generato dalla pagina.

## Rifare le prove

Servono Python 3.13, Node, Microsoft Edge e un `git clone` del progetto. Lo ZIP di GitHub non basta: `lettura.py` prende lo strumento di ChatGPT dal commit `b99282f`, nel branch `modello/chatgpt`. Nessuno script modifica il gioco.

Dalla cartella `claude/`:

```
pip install zxing-cpp==3.2.3 opencv-python-headless==5.1.0.95 numpy==2.6.0 scipy==1.18.1 pillow==13.0.0 playwright==1.66.1 pygame-ce==2.5.9 miniaudio==1.73 zopfli==0.4.3 segno==1.6.6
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
python stress/correzione.py
python stress/prestazioni.py
```

- **Risultati.** Ogni comando dura al massimo un minuto e mezzo, scrive il suo rapporto in [`stress/rapporti/`](stress/rapporti) e alla fine elenca i controlli superati e quelli falliti. Alcuni aggiornano anche le immagini.
- **Errori previsti.** Uno script termina con un errore se un controllo fallisce. Per i fallimenti descritti qui succede con `gioco.py`, `parita.py` e `fedelta.py`; con `gioco.py firefox --diagnosi` no.
- **Tempi.** Lancia `prestazioni.py` da solo e a computer fermo.
- **Scaricamenti.** `spazio.py` e `correzione.py` scaricano terser e le sue dipendenze. `prestazioni.py` misura l'originale con pygame 2.1.2 solo se è installato [`uv`](https://docs.astral.sh/uv/), che la prima volta scarica circa 30 MB.

## Scheda

| | |
|---|---|
| Modello | Claude Opus 5.6, in Claude Code |
| Data delle prove | 31 dicembre 2026 |
| Testo provato | SHA-256 `c814a68467dcd4476060d16eb882303b5bf2de886ed3a198e89fffd2a1ff9583` |
| Interventi umani | la richiesta delle prove, la domanda sull'iPhone e le prove sul Galaxy A56 |
| Tempo e tentativi per creare il gioco | sconosciuti |
