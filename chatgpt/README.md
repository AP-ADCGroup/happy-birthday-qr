# Happy Birthday<3 · 2022

[Gioca dal documento estratto dal QR](gioca.html) · [Stampa A4](output/pdf/HappyBirthday.pdf) · [PNG](HappyBirthday.png) · [SVG](HappyBirthday.svg) · [Confronta le immagini](confronto/index.html)

[Android](#su-android) · [iOS (iPhone)](#su-iphone-con-comandi-rapidi) · [Comandi di gioco](#comandi-di-gioco)

Il QR contiene tutto il gioco. Mostra il [PNG a schermo intero](HappyBirthday.png) su un altro dispositivo oppure stampa il [PDF](output/pdf/HappyBirthday.pdf) al 100%, lasciando libero il bordo bianco. Per giocare offline puoi attivare la modalità aereo e spegnere il Wi-Fi prima della scansione.

## Su Android

1. **Scansiona il QR** con la fotocamera o il lettore QR del telefono. Inquadra tutto il quadrato, bordo bianco compreso.
2. Scegli **Copia** per copiare **tutto il testo** della scansione. Inizia con `data:text/html,` e contiene il gioco.
3. Apri una nuova scheda in **Firefox** o **Microsoft Edge**. **Evita Chrome**, perché può avviare una ricerca invece di aprire il gioco.
4. **Incolla** il testo nella **barra degli indirizzi** e premi **Vai**.

Se compare una ricerca, annullala e prova l’altro browser. Se la pagina resta bianca, controlla di aver copiato anche la parte finale `%3C/script%3E`. Se manca, ripeti la scansione e copia il risultato completo.

## Su iPhone con Comandi Rapidi

**Avvio confermato su iPhone 11.** Serve [iOS 16.4 o successivo](https://webkit.org/blog/13966/webkit-features-in-safari-16-4/#compression-streams-api). Se hai già **Comandi Rapidi** sul telefono, non devi installare nulla.

### Prima volta

In **Comandi Rapidi** tocca **+**. Aggiungi queste tre azioni in ordine.

1. Cerca **QR** e scegli **Scansiona un codice a barre o QR**.
2. Aggiungi **URL**. Tocca il campo dell’indirizzo, cancella l’eventuale testo di esempio e seleziona come variabile **il risultato della scansione**. Lascia solo la variabile, senza `https://` davanti.
3. Aggiungi **Apri URL** e usa come indirizzo il risultato dell’azione **URL** del punto 2.

Salva il comando con un nome facile da riconoscere, ad esempio **Happy Birthday**. [Guida Apple alle azioni URL e Apri URL](https://support.apple.com/it-it/guide/shortcuts/apd68802640c/ios).

### Ogni volta che vuoi giocare

1. Apri **Comandi Rapidi** e tocca **Happy Birthday**.
2. Se richiesto, consenti l’accesso alla fotocamera e inquadra tutto il QR, bordo bianco compreso.
3. Quando compare la moto, ruota l’iPhone in orizzontale e trascina il dito per guidare.

**Se compare una ricerca**, annullala e avvia la scansione dal comando salvato. Con questa procedura non devi copiare il testo del QR nella barra di Safari o Chrome. Se sei già in Comandi Rapidi, controlla che il campo **URL** contenga solo il risultato della scansione.

<details>
<summary>Se il gioco ancora non si apre</summary>

- **Per isolare il passaggio a Safari**, sostituisci per una prova la variabile nell’azione URL con `data:text/html,%3Cb%3EOK%3C/b%3E`. Se appare **OK** in grassetto, rimetti la variabile. Se iOS rifiuta anche questo indirizzo breve, il problema si presenta già senza il gioco.
- **Per controllare la lettura**, dopo la scansione usa temporaneamente l’azione Conta impostata su caratteri e visualizza il risultato. Il nuovo testo è lungo **4.093** caratteri, inizia con `data:text/html,` e finisce con `%3C/script%3E`. La versione precedente ne aveva 4.163. Se il testo è tagliato, ripeti la scansione a distanza ravvicinata.
- **Se la lettura è completa ma l’URL viene alterato**, puoi provare [la conversione in Base64](https://romaevt.com/blog/open-html-files-with-javascript-on-iphone-and-ipad/) con il nuovo QR. Tra la scansione e URL, usa **Sostituisci testo** per eliminare `data:text/html,`, poi **Codifica URL** in modalità **Decodifica** e **Codifica in Base64** senza interruzioni di riga. Nell’azione URL scrivi `data:text/html;base64,` seguito subito dalla variabile Base64. Lascia **Apri URL** alla fine. Anche questa prova richiede che iOS consenta l’apertura di `data:`.

</details>

## Comandi di gioco

**Guida** tenendo un dito in qualsiasi punto e spostandolo nella direzione voluta. Rilascia per fermarti e avviare la musica se il browser supporta Web Audio. In orizzontale si vede meglio. Quando la moto scende sotto la strada e la scena si ferma, tocca di nuovo. Sulla tastiera usa le frecce e lo spazio per ripartire. Come nel 2022, si può uscire dai lati e dall'alto. Per tornare indietro usa la direzione opposta.

Tutti i formati rappresentano **lo stesso QR**. Le pagine e gli script nella cartella servono allo sviluppo e al confronto, non occorre trasferirli sul telefono. [Dettagli e prove](TECNICA.md) · [Stampa e letture](QR.md) · [Musica](audio/README.md)

