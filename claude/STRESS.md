# Stress test della versione di Claude

**Se domani rimanesse solo questo QR, potremmo ancora giocare? Sul computer sì, con Edge, con Firefox e con WebKit, il motore di Safari. Sul telefono questa versione non è ancora stata provata.**

La prima versione, provata su un Galaxy A56, non partiva. La seconda, su un iPhone 11, faceva partire una ricerca al posto del gioco. Questa è la terza, [adattata all'iPhone](#6-su-iphone-partiva-una-ricerca-ora-cè-una-strada-da-provare-sul-telefono). Qui ci sono i risultati di tutte, con i fallimenti documentati prima di correggerli. Ogni rapporto riporta le impronte SHA-256 dei file provati. La procedura segue lo `STRESS.md` di ChatGPT, così i risultati si possono confrontare.

## In breve

| Prova | Claude, prima versione | Claude, versione attuale | ChatGPT ¹ |
|---|---|---|---|
| iPhone 11 | non provata | da provare; la seconda versione ❌ faceva partire una ricerca ² | giocabile con Comandi Rapidi ² |
| Galaxy A56 con Firefox | ❌ non parte | QR di prova: giocabile ² | giocabile |
| Galaxy A56 con Edge | ❌ non parte | QR di prova: giocabile ² | giocabile |
| Galaxy A56 con Chrome | ❌ non si apre | ❌ non può aprirsi ³ | non si apre: parte una ricerca |
| 120 letture simulate del QR | 94 esatte, 0 errate | seconda versione: 94 esatte, 26 mancate, 0 errate ⁴ | 91 esatte, 29 mancate, 0 errate |
| Avvio senza rete sul computer | Edge 5 su 5, ❌ Firefox 0 su 5 | Edge, Firefox e WebKit, 5 su 5 | riuscito in Edge e Firefox |
| 100 cadute e ripartenze ⁵ | Edge 100, ❌ Firefox 0 | 100 su 100 in ciascuno dei tre | 100 su 100 in ciascun browser |
| 6.000 passi contro l'originale ⁶ | ❌ missili in ritardo di 1 o 2 passi | ❌ missili in ritardo di 1 passo dopo una ripartenza; il resto è identico | nessuna divergenza nelle posizioni verificate |
| Ciclo musicale | 55,275 s, 16 note su 80 sovrapposte | 55,275 s, 80 note giuste su 80 | 15,238 s |
| Spazio nel QR | 23.570 bit su 23.648 | 23.412 bit su 23.648 | 23.588 bit su 23.648 |

<sub>¹ Dal suo `chatgpt/STRESS.md` del commit `5f51417`, che oggi non è più nel progetto. Nel frattempo ChatGPT ha cambiato il suo QR: tranne la riga dell'iPhone, sono numeri della sua versione precedente.<br>
² Le prove sui telefoni le ha fatte una persona. Sull'A56 ha provato la mia prima versione, il QR di prova e la versione di ChatGPT: ha inquadrato il codice, copiato il testo e lo ha incollato nella barra degli indirizzi. Sull'iPhone 11 ha provato la mia seconda versione, con Safari e con Chrome, e poi quella di ChatGPT con Comandi Rapidi.<br>
³ Lì Chrome fa partire una ricerca anche con un indirizzo di 17 caratteri, `data:text/html,OK`.<br>
⁴ Non l'ho potuta rifare: lo strumento di ChatGPT non è più nel progetto. [Con la mia simulazione](#lettura-del-qr) i due QR si leggono allo stesso modo.<br>
⁵ Le mie sono in tempo reale, le sue in tempo simulato.<br>
⁶ Un passo è un aggiornamento del gioco e dura 9,3 millesimi di secondo.</sub>

## Che cosa non andava, e che cosa è cambiato

### 1. Sul telefono la scena non compariva: corretto

In una prova sull'A56, con un browser non annotato, il tocco avviava la musica e girava lo schermo, ma il gioco non appariva mai. In Firefox sul computer succedeva la stessa cosa, e lì la causa si vedeva: **il gioco aspettava l'immagine dello sfondo prima di partire, e Firefox la rifiutava**. Gli errori erano due, entrambi miei:

- **Immagine accorciata troppo.** Per risparmiare 8 byte avevo tolto la scatola `mdat`, che racchiude i dati dell'immagine. Edge sul computer lo tollerava, Firefox no. Ora c'è.
- **Nessun piano di riserva.** Se il browser rifiutava l'immagine, la partita non cominciava mai. Ora si gioca lo stesso, davanti a una sfumatura blu con le finestre accese.

Un [QR di prova](stress/versione-di-prova/QR-di-prova.png) con queste due correzioni ha funzionato sull'A56 con Firefox e con Edge, e ha girato da solo lo schermo in orizzontale. Le versioni successive partono da lì.

### 2. La guida indicava una strada che non funziona: corretta

Diceva di toccare **Condividi** e scegliere **Chrome**. L'avevo dedotto leggendo il codice di Chrome, senza provarlo su un telefono. La strada giusta è copiare il testo e incollarlo nella barra degli indirizzi di Firefox o di Edge. Ora lo dicono anche il foglio da stampare e il README.

### 3. I missili erano in ritardo: corretto in parte

Nella prima partita ora coincidono con l'originale in ogni passo. Dopo una ripartenza restano indietro di 3 pixel, cioè di 9 millesimi di secondo: nell'originale la partita che riparte ha un fotogramma in più.

### 4. La musica aveva due difetti: uno corretto

- **Note sovrapposte: corretto.** In 16 frasi su 24 la seconda nota non si fermava quando partiva la terza, e per 0,24 secondi suonavano insieme.
- **Batteria tagliata: resta.** Tutti i 50 colpi di rullante e circa 40 colpi di cassa su 51 superano per un istante il volume massimo. È lo 0,26% dei campioni; nell'originale non succede mai. Per evitarlo dovrei abbassare tutta la musica.

### 5. Il dito fuori dalla scena perdeva il controllo: corretto quasi del tutto

Senza schermo intero, chi trascinava il dito sotto la scena faceva partire la moto, che poi continuava da sola. Ora la scena occupa quasi tutto lo schermo senza deformarsi, e il dito guida anche da sopra e da sotto. Se è il telefono ad annullare il gesto, la moto ora si ferma. Il difetto resta se il dito parte dalla riga del titolo o dall'ultima striscia in fondo, circa il 4% dello schermo: un tocco sulla scena ferma la moto.

### 6. Su iPhone partiva una ricerca: ora c'è una strada, da provare sul telefono

**Perché succede.** La Fotocamera dell'iPhone non apre mai gli indirizzi `data:`. Fino a 4.000 caratteri li rifiuta con "Nessun dato utilizzabile". Quelli più lunghi li tratta come testo semplice, e la scritta gialla cerca quel testo sul web. Vale per qualunque QR di questo tipo, compreso il nuovo: è una scelta di Apple e il QR non può cambiarla. L'ho letto nel codice di iOS 17.7, 26.6.2 e 27.3.1, e coincide con quello che si è visto sull'iPhone 11.

**La strada da usare.** L'app Comandi Rapidi legge il QR e passa l'indirizzo a Safari. Sull'iPhone 11 ha funzionato con il QR di ChatGPT. Le istruzioni sono nella [guida](LEGGIMI.md#su-iphone-con-comandi-rapidi) e sul foglio da stampare.

**Che cosa ho cambiato nel testo.** Un'app può rifiutare un indirizzo che contiene caratteri non ammessi. Il mio ne aveva 37, come `<`, `"` e `{`: iOS di solito li corregge, ma non in tutti i passaggi e non in tutte le versioni. Ora non ce n'è nessuno: in chiaro restano 150 caratteri, e il decodificatore è scritto dentro le cifre.

**Che cosa ho cambiato nel gioco**, perché regga meglio su iPhone:

- Non usa più `OffscreenCanvas`: dovrebbe bastare iOS 15 invece di iOS 16.4.
- Se manca l'audio, si gioca senza musica. Prima non partiva.
- Con il telefono in silenzioso la musica dovrebbe sentirsi lo stesso, da iOS 16.4.
- Tenendo premuto il dito non compare più la lente di selezione del testo, che toglieva il dito alla guida.
- L'immagine ha tutte le parti che la norma chiede: il lettore di Apple potrebbe essere più severo di quelli del computer.

**Che cosa è costato.** Lo sfondo è sceso da 770 a 615 byte: è un po' più sfocato di prima e qualche insegna è più spenta (17,1 decibel invece di 17,3).

## Lettura del QR

**Il QR attuale e quello della seconda versione si leggono allo stesso modo:** ZXing riconosce 48 foto su 48 per l'attuale e 48 per la seconda, ZBar 3 e 5. Sono fotografie simulate con inclinazione, sfocatura, rumore e ombre, [con lo stesso script](strumenti/simula-scansione.py) e nelle stesse condizioni.

La prova che segue riguarda la seconda versione. [Uno script](stress/lettura.py) usava lo strumento di ChatGPT, senza modifiche, nelle sue stesse 120 condizioni; oggi quello strumento non è più nel progetto e la prova non si può rifare. Sono letture esatte su 10. Il lato indicato comprende il bordo bianco.

| Ripresa | 945 px | 756 px | 567 px | 378 px |
|---|---:|---:|---:|---:|
| Frontale | 10 | 10 | 10 | 3 |
| Inclinata | 10 | 10 | 10 | 3 |
| Obliqua | 10 | 10 | 8 | 0 |

**Le letture in più rispetto a ChatGPT non indicano un codice migliore.** La prova fissa il lato dell'immagine, e il mio bordo bianco è più stretto (4 moduli invece di 6), quindi i quadratini risultano più grandi del 2%. Con lo stesso bordo le letture esatte sono 90, contro le sue 91: nessuna differenza che conti. [Rapporto](stress/rapporti/seconda-versione/lettura.json)

Conta anche l'app che legge: ZXing riconosce tutte le foto simulate, ZBar quasi nessuna.

## Avvio, comandi e ripartenze

Il testo è letto dal PNG e aperto in un browser senza rete e con profilo vuoto. Le cadute sono vere: freccia giù fino a finire sotto la strada, in tempo reale.

| | Edge 159 | Firefox 162 | WebKit 27.2 ⁷ |
|---|---|---|---|
| Avvii riusciti, con la scena visibile | 5 su 5 | 5 su 5 | 5 su 5 |
| Richieste esterne | 0 | 0 | 0 |
| Diagonale e missile che attraversa la moto | sì | sì | sì |
| Ripartenze con SPAZIO | 50 su 50 | 50 su 50 | 50 su 50 |
| Ripartenze con un tocco | 50 su 50 | 50 su 50 | 50 su 50 |
| La musica si sente e parte una volta sola | sì | sì | non provata |
| Il dito guida e la moto si ferma quando lo alzo | sì, in tre punti dello schermo | sì, gesto generato dalla pagina | sì, gesto generato dalla pagina |
| Rapporto | [edge](stress/rapporti/gioco-edge.json) | [firefox](stress/rapporti/gioco-firefox.json) | [webkit](stress/rapporti/gioco-webkit.json) |

<sub>⁷ È il motore di Safari, ma nella versione per Windows, che non ha né l'audio né le immagini AVIF: si gioca senza musica, davanti alla sfumatura di riserva. Un iPhone recente li ha entrambi. Con quei due pezzi sostituiti funziona anche il resto: [diagnosi](stress/rapporti/gioco-webkit-diagnosi.json).</sub>

**Il testo può arrivare ritoccato, e il gioco parte lo stesso.** L'ho provato in quattro forme, in tutti e tre i browser: com'è nel QR, con uno spazio davanti e un a capo in fondo, riletto dalla barra dopo una ricerca, e con `<` e `>` al posto dei codici. [Rapporto](stress/rapporti/strade.json)

## iPhone: che cosa cambia

**Questa versione non è ancora stata provata su un iPhone vero.** Queste sono le differenze che conosco:

| Differenza | Effetto su questo gioco |
|---|---|
| La Fotocamera non apre gli indirizzi `data:` | serve Comandi Rapidi. Si può anche copiare il testo e incollarlo in Safari: secondo il codice di iOS si apre, ma nessuno l'ha ancora provato |
| I browser dell'iPhone usano [quasi sempre WebKit](https://developer.apple.com/app-store/review/guidelines/), il motore di Safari | il gioco parte anche in WebKit per Windows. Firefox per iPhone però, secondo il suo codice, blocca questi indirizzi |
| L'immagine passa dal lettore di Apple | se la rifiuta, si gioca davanti alla sfumatura blu |
| Su iOS 15 manca il lettore delle immagini AVIF | stessa cosa: si gioca davanti alla sfumatura blu. Con versioni ancora precedenti il gioco non parte |
| [Lo schermo intero c'è solo su iPad](https://developer.mozilla.org/docs/Web/API/Element/requestFullscreen) | la scena si adatta: in verticale si vede tutta, in orizzontale 397 righe su 400 |
| In modalità silenziosa l'iPhone [spegne i suoni generati dal codice](https://bugs.webkit.org/show_bug.cgi?id=237322) | da iOS 16.4 il gioco chiede di suonare lo stesso. Con versioni precedenti va avanti senza musica |
| Dopo l'apertura Safari accorcia a 4.096 caratteri il testo nella barra | per rigiocare ricarica la pagina: premendo di nuovo Vai si aprirebbe un testo tagliato |

Le righe visibili sono misurate su WebKit per Windows con lo schermo di un iPhone 17: [orizzontale](stress/immagini/iphone-orizzontale.jpg), [verticale](stress/immagini/iphone-verticale.jpg). Il resto viene dal codice di iOS e dei browser, letto e non eseguito.

### Prova su un telefono vero

1. **Su iPhone** prepara il comando descritto nella [guida](LEGGIMI.md#su-iphone-con-comandi-rapidi), avvialo e inquadra il QR. **Su Android** inquadra il QR, copia tutto il testo, incollalo nella barra degli indirizzi di Firefox o di Edge e premi Vai.
2. Aspetta 10 secondi e guarda lo schermo.
3. Toccalo, poi trascina il dito.

Annota modello, versione del sistema, browser, app usata per leggere il codice e che cosa vedi.

| Che cosa vedi | Che cosa significa |
|---|---|
| Parte una ricerca | hai toccato la scritta gialla della Fotocamera, oppure il browser non apre questo tipo di indirizzo |
| Comandi Rapidi mostra un errore | manca un'azione, oppure nel campo di URL c'è altro oltre alla variabile |
| Pagina tutta bianca, senza titolo | il testo è incompleto o alterato: sono 6.796 caratteri e finisce con `@%3E` |
| C'è il titolo, ma non la scena, e toccando non parte la musica | al browser manca una funzione |
| Sfumatura blu con le finestre accese | si gioca, ma il browser ha rifiutato l'immagine |
| Città a colori, moto e missili | funziona |

## 6.000 passi contro l'originale

Il `main.py` del 2022 e il gioco letto dal QR ricevono gli stessi comandi e gli stessi numeri casuali. Si confronta il punto in cui ogni oggetto viene disegnato. Nel percorso ci sono 17 cadute, tasti opposti premuti insieme e uscite dallo schermo.

| Oggetto | Passi con posizione identica |
|---|---:|
| Moto, strada, sfondo, torta | 5.983 su 5.983 |
| Cadute | 17 su 17, negli stessi passi |
| Missili, prima partita | 390 su 390 |
| Missili, dopo una ripartenza | ❌ 0 su 5.593: altezza giusta, ma 3 pixel più indietro |

I 17 passi delle cadute sono esclusi dal confronto delle posizioni, perché lì l'originale mostra già la partita nuova. [Rapporto](stress/rapporti/parita.json)

**I missili non colpiscono mai, come nel 2022.** In 372 passi la moto e un missile si sovrappongono e non succede nulla, in nessuna delle due versioni. Il codice originale controlla l'urto usando la larghezza della moto al posto dell'altezza, e così la condizione non può mai avverarsi.

## Grafica

![Sopra l'originale, sotto la replica, nello stesso istante di gioco](stress/immagini/confronto.webp)

| | Risultato |
|---|---|
| Moto | 13 pixel di sagoma diversi su 3.253 |
| Missile | 3 pixel di sagoma diversi su 1.267 |
| Torta | sagoma identica; in 13 pixel il colore si scosta di oltre 11 livelli su 255, fino a 86 |
| Città | 17,1 dB. Per confronto: tinta unita 13,2 dB, originale molto sfocato 18,3 dB |
| Strada | stesso colore; linea gialla nello stesso punto ma più regolare, senza due trattini bianchi; grana più leggera (11,6 contro 15,1) |

I decibel misurano la vicinanza all'originale: più sono, meglio è. In parole semplici, la città conserva colori e volumi come una foto molto sfocata, ma perde palazzi, volti e scritte piccole. I bordi sfumati delle sagome diventano netti. Le finestre accese sono casuali e cambiano a ogni avvio. [Rapporto](stress/rapporti/fedelta.json)

## Musica

| | Originale | Replica |
|---|---|---|
| Durata del ciclo | 55,275 s | 55,275 s |
| La nota giusta è la più forte | 78 su 80 | 80 su 80 |
| Volume medio | 0,178 | 0,179 |
| Canali | stereo, 44,1 kHz | mono, 24 kHz |

In media gli attacchi delle note sono sfasati di 5 millesimi di secondo. La somiglianza armonica è 0,88 su 1; alzando la replica di un semitono scende a 0,58, quindi la misura distingue davvero le note. Manca il breve passaggio a metà brano. [Rapporto](stress/rapporti/fedelta.json)

## Prestazioni

Misurate in Edge sul computer, con uno schermo a 60 Hz. Il rallentamento del processore imita un telefono più lento, ma non lo sostituisce.

| | Processore pieno | 4 volte più lento | 6 volte più lento |
|---|---:|---:|---:|
| Primo fotogramma, mediana | 0,8 s | 2,7 s | 4,4 s |
| Fotogrammi al secondo | 60 | 59 | 60 |
| Passi di gioco al secondo | 109 | 109 | 109 |

- **Fino al primo fotogramma lo schermo resta vuoto.** I tempi dipendono da quanto è libero il computer: provate a turno sullo stesso computer, le tre versioni partono in tempi uguali.
- **La velocità non dipende dallo schermo:** in una simulazione è la stessa da 30 a 144 Hz.
- **Dopo un'ora in secondo piano**, simulata, il gioco si ferma circa due secondi per recuperare. Dopo diverse ore può fermarsi per alcuni secondi.
- **L'originale chiede 200 passi al secondo**, ma con pygame 2.1.2 ne fa da 105 a 109, secondo la misura, quando Windows rispetta il timer preciso. Quando non lo fa scende a 60-67. La replica è regolata su 107,5.

[Rapporto](stress/rapporti/prestazioni.json)

## Spazio e compressione

| Contenuto del QR | Byte |
|---|---:|
| Codice, musica e testata dell'immagine | 1.568 |
| Sfondo | 649 |
| Avvio e decodificatore | 375 |
| Moto, missile, torta | 317 |
| **Totale con le intestazioni del QR** | **2.927 su 2.956** |

L'originale occupa 9.592.719 byte: 3.278 volte tanto. Il QR si ricostruisce identico dai sorgenti.

- **Le correzioni ci stanno per due motivi.** Lo sfondo è più leggero, e i nomi delle variabili li sceglie [uno strumento](strumenti/nomi.mjs) che cerca quelli più economici: circa 26 byte in meno, senza cambiare il programma.
- **Il compressore su misura conviene di poco.** Codice e sagome occupano 2.206 byte, decodificatore compreso. Con DEFLATE sarebbero 2.248, senza contare il codice per aprirli.
- **AV1 rende molto.** A parità di qualità, lo sfondo in WebP peserebbe circa 1.174 byte invece di 758, contenitore compreso.

[Rapporto](stress/rapporti/spazio.json)

## Compromessi

- **Città riconoscibile invece che nitida.** Un quarto dello spazio va allo sfondo originale, ridotto all'osso.
- **Canzone intera invece che timbri fedeli.** C'è tutta la durata, con suoni sintetizzati in mono.
- **Poco margine.** Restano 29 byte: quasi ogni aggiunta futura dovrà togliere qualcos'altro.
- **Testo lungo.** Sono 6.796 caratteri, quasi tutti cifre: di più da copiare e incollare.

## Limiti di queste prove

- **Questa versione non è ancora stata aperta su un telefono**, né su iPhone né su Android. Sull'A56 è stato provato il QR di prova: da allora sono cambiati la forma del testo, il decodificatore, lo sfondo e vari dettagli del gioco.
- **Quello che scrivo sull'iPhone viene dalla lettura del codice**, tranne le prove fatte sull'iPhone 11. Fotocamera, Comandi Rapidi e Safari non girano su un computer Windows.
- **Le letture sono simulate.** Non dicono quanto spesso riesce la scansione di un foglio vero.
- **I browser sono aperti da uno strumento automatico**, che carica direttamente l'indirizzo. Sul computer non ho provato a incollarlo a mano.
- **Della prova sull'A56 non conosco** le versioni dei browser, l'app usata per leggere il codice, né se in Edge la città era a colori. **Di quella sull'iPhone 11** non conosco la versione di iOS.

## Rifare le prove

Servono Python 3.13, Node, Microsoft Edge e un `git clone` del progetto. Nessuno script modifica il gioco.

Dalla cartella `claude/`:

```
pip install zxing-cpp==3.2.3 opencv-python-headless==5.1.0.95 numpy==2.6.0 scipy==1.18.1 pillow==13.0.0 playwright==1.66.1 pygame-ce==2.5.9 miniaudio==1.73 zopfli==0.4.3
python -m playwright install firefox webkit

python stress/strade.py
python stress/gioco.py edge
python stress/gioco.py firefox
python stress/gioco.py webkit
python stress/gioco.py webkit --diagnosi
python stress/parita.py
python stress/fedelta.py
python stress/spazio.py
python stress/prestazioni.py
```

- **Risultati.** Ogni comando dura al massimo un minuto e mezzo, scrive il suo rapporto in [`stress/rapporti/`](stress/rapporti) e alla fine elenca i controlli superati e quelli falliti. Alcuni aggiornano anche le immagini.
- **Errori previsti.** Uno script termina con un errore se un controllo fallisce. Succede con `parita.py` e `fedelta.py`, per i motivi spiegati sopra.
- **Lettura del QR.** `lettura.py` oggi si ferma: cerca lo strumento di ChatGPT nel commit `b99282f`, che non è più nel progetto.
- **Tempi.** Lancia `gioco.py` e `prestazioni.py` da soli e a computer fermo: misurano velocità reali.
- **Scaricamenti.** `spazio.py` scarica terser e le sue dipendenze. `prestazioni.py` misura l'originale con pygame 2.1.2 solo se è installato [`uv`](https://docs.astral.sh/uv/), che la prima volta scarica circa 30 MB.
- **Versioni precedenti.** I rapporti della prima sono in [`stress/rapporti/prima-versione/`](stress/rapporti/prima-versione). Della seconda resta la [lettura](stress/rapporti/seconda-versione/lettura.json); gli altri sono nella cronologia di git.

## Scheda

| | |
|---|---|
| Modello | Claude Opus 5.6, in Claude Code |
| Data delle prove | 31 dicembre 2026 |
| Testo provato | SHA-256 `e661fffb4db92eb0f69fd87ba610715aba84220045556373ab1ba1e1456145db` |
| Seconda versione | SHA-256 `26102363a670de36517705251793e8eb18db32a47add4c033f9792d34213ce66` |
| Prima versione | SHA-256 `c814a68467dcd4476060d16eb882303b5bf2de886ed3a198e89fffd2a1ff9583` |
| Interventi umani | la richiesta delle prove, la domanda sull'iPhone, le prove sul Galaxy A56 e sull'iPhone 11, la scelta di correggere |
| Tempo e tentativi per creare il gioco | sconosciuti |
