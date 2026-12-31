# Happy Birthday<3 · 2022

[Gioca dal documento estratto dal QR](gioca.html) · [Stampa A4](output/pdf/HappyBirthday.pdf) · [PNG](HappyBirthday.png) · [SVG](HappyBirthday.svg) · [Confronta le immagini](confronto/index.html)

## Su iPhone con Comandi Rapidi

**Avvio confermato su iPhone 11.** Apri **Comandi Rapidi** e crea una volta sola un comando per leggere il QR. Il gioco è tutto nel codice e puoi avviarlo offline. Se hai già Comandi Rapidi sul telefono, non devi installare nulla. Per aprire il gioco serve [iOS 16.4 o successivo](https://webkit.org/blog/13966/webkit-features-in-safari-16-4/#compression-streams-api).

### Prima volta

In **Comandi Rapidi** tocca **+**. Aggiungi queste tre azioni in ordine.

1. Cerca **QR** e scegli **Scansiona un codice a barre o QR**.
2. Aggiungi **URL**. Tocca il campo dell’indirizzo, cancella l’eventuale testo di esempio e seleziona come variabile **il risultato della scansione**. Lascia solo la variabile, senza `https://` davanti.
3. Aggiungi **Apri URL** e usa come indirizzo il risultato dell’azione **URL** del punto 2.

Salva il comando con un nome facile da riconoscere, ad esempio **Happy Birthday**. [Guida Apple alle azioni URL e Apri URL](https://support.apple.com/it-it/guide/shortcuts/apd68802640c/ios).

### Ogni volta che vuoi giocare

1. Mostra il [QR a schermo intero](HappyBirthday.png) su un altro dispositivo oppure stampa il [PDF](output/pdf/HappyBirthday.pdf) al 100%. Per provare l’avvio offline, attiva la modalità aereo e spegni il Wi-Fi prima della scansione.
2. In **Comandi Rapidi** tocca **Happy Birthday**. Se richiesto, consenti l’accesso alla fotocamera e inquadra tutto il QR, bordo bianco compreso.
3. Quando compare la moto, ruota l’iPhone in orizzontale e trascina il dito per guidare.

**Se compare una ricerca**, annullala e avvia la scansione dal comando salvato. Con questa procedura non devi copiare il testo del QR nella barra di Safari o Chrome. Se sei già in Comandi Rapidi, controlla che il campo **URL** contenga solo il risultato della scansione.

<details>
<summary>Se il gioco ancora non si apre</summary>

- **Per isolare il passaggio a Safari**, sostituisci per una prova la variabile nell’azione URL con `data:text/html,%3Cb%3EOK%3C/b%3E`. Se appare **OK** in grassetto, rimetti la variabile. Se iOS rifiuta anche questo indirizzo breve, il problema si presenta già senza il gioco.
- **Per controllare la lettura**, dopo la scansione usa temporaneamente l’azione Conta impostata su caratteri e visualizza il risultato. Il nuovo testo è lungo **4.093** caratteri, inizia con `data:text/html,` e finisce con `%3C/script%3E`. La versione precedente ne aveva 4.163. Se il testo è tagliato, ripeti la scansione a distanza ravvicinata.
- **Se la lettura è completa ma l’URL viene alterato**, puoi provare [la conversione in Base64](https://romaevt.com/blog/open-html-files-with-javascript-on-iphone-and-ipad/) con il nuovo QR. Tra la scansione e URL, usa **Sostituisci testo** per eliminare `data:text/html,`, poi **Codifica URL** in modalità **Decodifica** e **Codifica in Base64** senza interruzioni di riga. Nell’azione URL scrivi `data:text/html;base64,` seguito subito dalla variabile Base64. Lascia **Apri URL** alla fine. Anche questa prova richiede che iOS consenta l’apertura di `data:`.

</details>

## Sul Galaxy A56

1. Mostra il PNG su un altro schermo o stampa il PDF al 100%. Il quadrato completo misura 16 cm. Lascia libero il bordo bianco.
2. In modalità aereo, con Wi-Fi spento, apri **Scansiona codice QR** dal pannello rapido Samsung. Inquadra il quadrato intero, da vicino, tenendo il telefono parallelo al foglio.
3. Se compare un comando di apertura e funziona, usalo. Se compare testo, scegli **Copia** per l'intero contenuto. Apri una scheda vuota del browser, incolla nella **barra degli indirizzi** e premi **Vai**. Se propone una ricerca, annulla. Il testo inizia con `data:text/html,` e finisce con `%3C/script%3E`. Non devi scrivere codice.
4. Se il lettore taglia il testo, prova un lettore QR generico offline con copia integrale. Se il browser rifiuta l'indirizzo, prova un altro browser già disponibile che accetti gli indirizzi data inseriti a mano. Nessuna modifica alle impostazioni di sicurezza.

## Comandi di gioco

**Guida** tenendo un dito in qualsiasi punto e spostandolo nella direzione voluta. Rilascia per fermarti e avviare la musica se il browser supporta Web Audio. In orizzontale si vede meglio. Quando la moto scende sotto la strada e la scena si ferma, tocca di nuovo. Sulla tastiera usa le frecce e lo spazio per ripartire. Come nel 2022, si può uscire dai lati e dall'alto. Per tornare indietro usa la direzione opposta.

L’avvio diretto dipende dalla gestione degli indirizzi `data:` da parte del lettore e del browser. Restano da verificare il Galaxy A56 e la lettura su carta. [Samsung descrive lo scanner](https://www.samsung.com/uk/support/mobile-devices/how-to-scan-qr-code-on-your-galaxy-phone-or-tablet/). [Mozilla distingue l'incolla esplicito dall'apertura tramite un'altra app](https://blog.mozilla.org/security/2017/11/27/blocking-top-level-navigations-data-urls-firefox-59/).

Tutti i formati rappresentano **lo stesso QR**. Le pagine e gli script nella cartella servono allo sviluppo e al confronto, non occorre trasferirli sul telefono. [Dettagli e prove](TECNICA.md) · [Stampa e letture](QR.md) · [Musica](audio/README.md)

