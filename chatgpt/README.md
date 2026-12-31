# Happy Birthday<3 · 2022

[Gioca dal documento estratto dal QR](gioca.html) · [Stampa A4](output/pdf/HappyBirthday.pdf) · [PNG](HappyBirthday.png) · [SVG](HappyBirthday.svg) · [Confronta le immagini](confronto/index.html)

## Su iPhone, anche alla prima scansione offline

Il QR contiene il gioco. Se Fotocamera, Safari o Chrome propongono una ricerca, **annulla**. Sul dispositivo provato, un iPhone 11, è successo anche incollando il testo della versione precedente. La nuova versione usa 4.093 caratteri e protegge il segno `+`. Nessuna delle due modifiche obbliga iOS a riconoscere `data:` come indirizzo.

Mostra il [PNG](HappyBirthday.png) su un altro schermo oppure stampa il [PDF](output/pdf/HappyBirthday.pdf) al 100%. Attiva la modalità aereo e spegni il Wi-Fi prima della prova. Serve [iOS 16.4 o successivo per la decompressione](https://webkit.org/blog/13966/webkit-features-in-safari-16-4/#compression-streams-api).

Se hai già **Comandi Rapidi** su iPhone, tocca **+** e aggiungi queste tre azioni nell’ordine indicato. Puoi creare il comando offline e riutilizzarlo.

1. **Scansiona un codice a barre o QR**. Cerca “QR” nell’elenco delle azioni.
2. **URL**. Tocca il campo dell’indirizzo, cancella il testo di esempio e seleziona come variabile il risultato della scansione. Deve occupare da solo tutto il campo, senza `https://` davanti.
3. **Apri URL**. Usa l’uscita dell’azione URL. Avvia il comando e inquadra il QR di questo gioco, bordo bianco compreso. Ruota il telefono in orizzontale.

Questo percorso evita la barra di ricerca. Apple documenta le azioni [URL e Apri URL](https://support.apple.com/it-it/guide/shortcuts/apd68802640c/ios). **L’apertura di questo gioco da Comandi Rapidi resta da verificare su iPhone**. Il test WebKit esegue il contenuto dopo la consegna al browser. Se Comandi Rapidi è stato rimosso, questa procedura non è disponibile senza reinstallarlo.

### Se non parte

- **Per isolare il passaggio a Safari**, sostituisci per una prova la variabile nell’azione URL con `data:text/html,%3Cb%3EOK%3C/b%3E`. Se appare **OK** in grassetto, rimetti la variabile. Se iOS rifiuta anche questo indirizzo breve, il problema si presenta già senza il gioco.
- **Per controllare la lettura**, dopo la scansione usa temporaneamente l’azione Conta impostata su caratteri e visualizza il risultato. Il nuovo testo è lungo **4.093** caratteri, inizia con `data:text/html,` e finisce con `%3C/script%3E`. La versione precedente ne aveva 4.163. Se il testo è tagliato, ripeti la scansione a distanza ravvicinata.
- **Se la lettura è completa ma l’URL viene alterato**, puoi provare [la conversione in Base64](https://romaevt.com/blog/open-html-files-with-javascript-on-iphone-and-ipad/) con il nuovo QR. Tra la scansione e URL, usa **Sostituisci testo** per eliminare `data:text/html,`, poi **Codifica URL** in modalità **Decodifica** e **Codifica in Base64** senza interruzioni di riga. Nell’azione URL scrivi `data:text/html;base64,` seguito subito dalla variabile Base64. Lascia **Apri URL** alla fine. Anche questa prova richiede che iOS consenta l’apertura di `data:`.

## Sul Galaxy A56

1. Mostra il PNG su un altro schermo o stampa il PDF al 100%. Il quadrato completo misura 16 cm. Lascia libero il bordo bianco.
2. In modalità aereo, con Wi-Fi spento, apri **Scansiona codice QR** dal pannello rapido Samsung. Inquadra il quadrato intero, da vicino, tenendo il telefono parallelo al foglio.
3. Se compare un comando di apertura e funziona, usalo. Se compare testo, scegli **Copia** per l'intero contenuto. Apri una scheda vuota del browser, incolla nella **barra degli indirizzi** e premi **Vai**. Se propone una ricerca, annulla. Il testo inizia con `data:text/html,` e finisce con `%3C/script%3E`. Non devi scrivere codice.
4. Se il lettore taglia il testo, prova un lettore QR generico offline con copia integrale. Se il browser rifiuta l'indirizzo, prova un altro browser già disponibile che accetti gli indirizzi data inseriti a mano. Nessuna modifica alle impostazioni di sicurezza.

## Comandi di gioco

**Guida** tenendo un dito in qualsiasi punto e spostandolo nella direzione voluta. Rilascia per fermarti e avviare la musica se il browser supporta Web Audio. In orizzontale si vede meglio. Quando la moto scende sotto la strada e la scena si ferma, tocca di nuovo. Sulla tastiera usa le frecce e lo spazio per ripartire. Come nel 2022, si può uscire dai lati e dall'alto. Per tornare indietro usa la direzione opposta.

L’avvio diretto dipende dalla gestione degli indirizzi `data:` da parte del lettore e del browser. Nessuna prova fisica del nuovo QR su iPhone, Galaxy o carta. [Samsung descrive lo scanner](https://www.samsung.com/uk/support/mobile-devices/how-to-scan-qr-code-on-your-galaxy-phone-or-tablet/). [Mozilla distingue l'incolla esplicito dall'apertura tramite un'altra app](https://blog.mozilla.org/security/2017/11/27/blocking-top-level-navigations-data-urls-firefox-59/).

Tutti i formati rappresentano **lo stesso QR**. Le pagine e gli script nella cartella servono allo sviluppo e al confronto, non occorre trasferirli sul telefono. [Dettagli e prove](TECNICA.md) · [Stampa e letture](QR.md) · [Musica](audio/README.md)

