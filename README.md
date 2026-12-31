<p align="center">
  <img src="https://raw.githubusercontent.com/AP-ADCGroup/happy-birthday-qr/modello/claude/claude/vetrina/testata.webp" width="100%" alt="Happy Birthday&lt;3. Una moto corre di notte davanti a una città al neon, con due missili in arrivo e una torta sulla strada.">
</p>

<h1 align="center">Un videogioco intero dentro un QR Code</h1>

<p align="center">
  Nel 2022 occupava 9,6 MB. Oggi puoi regalarlo su carta.<br>
  Nel QR ci sono la città, la musica e tutto il codice per giocare senza internet.
</p>

<p align="center">
  <img src=".github/immagini/etichetta-qr.svg" height="24" alt="QR Code: versione 40-L">
  <img src=".github/immagini/etichetta-peso.svg" height="24" alt="Gioco intero: meno di 3 KB">
  <img src=".github/immagini/etichetta-rete.svg" height="24" alt="Rete: 0 richieste">
  <img src=".github/immagini/etichetta-codice.svg" height="24" alt="Fatto con HTML e JavaScript">
</p>

<p align="center">
  <a href="#le-versioni">Le versioni</a> ·
  <a href="#come-si-gioca">Come si gioca</a> ·
  <a href="#dentro-il-qr">Dentro il QR</a> ·
  <a href="#due-strade-diverse">Due strade diverse</a> ·
  <a href="#per-chi-ci-lavora">Per chi ci lavora</a>
</p>

<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset=".github/immagini/anteprima-ferma.webp">
    <img src="https://raw.githubusercontent.com/AP-ADCGroup/happy-birthday-qr/modello/claude/claude/vetrina/anteprima.webp" width="780" alt="Un QR Code si colora, si rompe in coriandoli e diventa il gioco: la moto schiva i missili davanti alla città. Poi succede lo stesso con il QR della seconda versione.">
  </picture>
  <br>
  <sub>È il gioco vero, registrato partendo solo dal testo letto nei due QR.</sub>
</p>

## Le versioni

**Tu cosa salveresti in 2.956 byte?** Le luci della città, la canzone per intero, persino un vecchio bug?

Ogni modello di IA riparte dal gioco del 2022 e lavora per conto suo. La sfida è far entrare il gioco in un solo QR Code, senza rimandare a un sito.

<table>
  <tr>
    <td width="50%" valign="top"><img src="claude/confronto/originale.png" width="100%" alt="Il gioco originale: una città cyberpunk dettagliata, la moto, due missili e la torta"></td>
    <td width="50%">
      <b>L'originale del 2022</b><br>
      Scritto in Python con Pygame. Lo sfondo pesa 7,6 MB, la canzone 1,8 MB.<br><br>
      In tutto <b>9,6 MB</b>: più di 3.000 volte lo spazio di un QR.
    </td>
  </tr>
  <tr>
    <td valign="top">
      <img src="https://raw.githubusercontent.com/AP-ADCGroup/happy-birthday-qr/modello/claude/claude/confronto/replica.png" width="100%" alt="La versione di Claude: la stessa città, sfocata, con tante piccole finestre accese"><br>
      <b>Claude</b><br>
      Parte dallo sfondo originale, ridotto a 615 byte. Le finestre accese cambiano a ogni avvio.
    </td>
    <td valign="top">
      <img src="chatgpt/confronto/replica.png" width="100%" alt="La versione di ChatGPT: la città ridisegnata a forme nette, con le insegne al neon"><br>
      <b>ChatGPT</b><br>
      Parte da zero: la città è ridisegnata dal codice, con forme nette e insegne al neon.
    </td>
  </tr>
  <tr>
    <td align="center">
      <a href="https://github.com/AP-ADCGroup/happy-birthday-qr/blob/modello/claude/claude/qr/HappyBirthday-QR.png"><img src="https://raw.githubusercontent.com/AP-ADCGroup/happy-birthday-qr/modello/claude/claude/qr/HappyBirthday-QR.png" width="370" alt="QR Code della versione di Claude"></a><br>
      <a href="https://github.com/AP-ADCGroup/happy-birthday-qr/blob/modello/claude/claude/qr/HappyBirthday-QR-A4.pdf"><b>PDF da stampare</b></a> · <a href="https://github.com/AP-ADCGroup/happy-birthday-qr/blob/modello/claude/claude/LEGGIMI.md">Guida</a> · <a href="https://github.com/AP-ADCGroup/happy-birthday-qr/blob/modello/claude/claude/DOCUMENTAZIONE.md">Come è fatta</a>
    </td>
    <td align="center">
      <a href="chatgpt/HappyBirthday.png"><img src="chatgpt/HappyBirthday.png" width="378" alt="QR Code della versione di ChatGPT"></a><br>
      <a href="chatgpt/output/pdf/HappyBirthday.pdf"><b>PDF da stampare</b></a> · <a href="chatgpt/README.md">Guida</a> · <a href="chatgpt/TECNICA.md">Come è fatta</a>
    </td>
  </tr>
</table>

## Come si gioca

**Sul computer** scarica lo ZIP, estrailo e fai doppio clic sul file del gioco:

- **Claude:** [scarica lo ZIP](https://github.com/AP-ADCGroup/happy-birthday-qr/archive/refs/heads/modello/claude.zip), poi apri `claude/sviluppo/gioco-sviluppo.html`
- **ChatGPT:** [scarica lo ZIP](https://github.com/AP-ADCGroup/happy-birthday-qr/archive/refs/heads/main.zip), poi apri `chatgpt/gioca.html`

**Sul telefono** mostra il QR a schermo intero su un altro dispositivo oppure stampa il PDF al 100%, senza “adatta alla pagina”. Per provare l’avvio offline, attiva la modalità aereo e spegni il Wi-Fi prima della scansione.

### Su Android

1. **Scansiona il QR** con la fotocamera o il lettore QR del telefono. Inquadra anche il bordo bianco.
2. Scegli **Copia** per copiare **tutto il testo** della scansione. Inizia con `data:text/html,` e contiene il gioco.
3. Apri **Firefox** o **Microsoft Edge**, **incolla** il testo nella **barra degli indirizzi** e premi **Vai**. **Evita Chrome**, perché può avviare una ricerca invece di aprire il gioco.
4. Tocca lo schermo per avviare la musica e tieni il telefono in orizzontale. Con la versione di Claude dovrebbe girare da solo.

> [!NOTE]
> La prova su Android con Firefox ed Edge ha riguardato la versione precedente di ChatGPT e un QR di prova di Claude. La versione attuale di Claude ha le stesse correzioni, ma [non è ancora stata provata su un telefono](https://github.com/AP-ADCGroup/happy-birthday-qr/blob/modello/claude/claude/STRESS.md). Resta da verificare la scansione su carta.
>
> Se vedi una pagina bianca, ripeti la scansione e controlla di aver copiato il testo per intero.

### Su iPhone con Comandi Rapidi

**Avvio confermato su iPhone 11 con il [QR di ChatGPT](chatgpt/HappyBirthday.png).** Serve iOS 16.4 o successivo. Se hai già **Comandi Rapidi**, puoi giocare senza installare nulla.

La prima volta apri **Comandi Rapidi**, tocca **+** e aggiungi queste tre azioni in ordine.

1. Cerca **QR** e scegli **Scansiona un codice a barre o QR**.
2. Aggiungi **URL**. Nel campo dell’indirizzo inserisci come variabile il **risultato della scansione**. Lascia solo la variabile, senza `https://` davanti.
3. Aggiungi **Apri URL** e seleziona il risultato dell’azione **URL** del punto 2.

Salva il comando come **Happy Birthday**. Ogni volta che vuoi giocare, tocca il comando e inquadra il QR per intero, bordo bianco compreso.

**Per il [QR di Claude](https://github.com/AP-ADCGroup/happy-birthday-qr/blob/modello/claude/claude/qr/HappyBirthday-QR.png) usa lo stesso comando.** Il suo testo è stato adattato a questa strada, ma [la nuova versione non è ancora stata provata su un iPhone](https://github.com/AP-ADCGroup/happy-birthday-qr/blob/modello/claude/claude/STRESS.md).

Se Safari o Chrome propongono una ricerca, annullala e avvia la scansione dal comando salvato. [Guida iOS e risoluzione dei problemi](chatgpt/README.md#su-iphone-con-comandi-rapidi).

### Comandi di gioco

| | Telefono | Computer |
|---|---|---|
| Guidare la moto | trascina il dito e tienilo giù | frecce |
| Ripartire dopo una caduta | un tocco | <kbd>SPAZIO</kbd> |

E il vecchio bug? Prova a guidare dritto contro un missile. Ti attraversa senza farti niente, proprio come nel 2022. Per perdere devi finire sotto la strada.

## Dentro il QR

Ogni colore mostra quanto spazio occupa una parte del gioco. I QR colorati si possono ancora leggere. Per ChatGPT, la mappa e le quote nella tabella si riferiscono alla versione precedente da 4.163 caratteri. Il [QR attuale](chatgpt/HappyBirthday.png) occupa [2.901 byte](chatgpt/qr-report.json).

<table>
  <tr>
    <td width="50%" align="center"><img src="https://raw.githubusercontent.com/AP-ADCGroup/happy-birthday-qr/modello/claude/claude/qr/mappa-colori.png" width="370" alt="QR della versione di Claude con i moduli colorati in base al contenuto"><br><b>Claude</b></td>
    <td width="50%" align="center"><img src=".github/immagini/mappa-chatgpt.png" width="370" alt="QR della versione di ChatGPT con i moduli colorati in base al contenuto"><br><b>ChatGPT</b></td>
  </tr>
</table>

| | Contenuto, in byte | Claude | ChatGPT |
|:-:|---|--:|--:|
| 🟪 | Città e strada | 1.090 | 1.177 |
| 🟧 | Moto, missili e torta | 457 | 476 |
| 🟦 | Musica | 439 | 248 |
| 🟨 | Regole e comandi | 557 | 703 |
| 🟥 | Avvio e decompressione | 383 | 344 |
| | **Totale, su 2.956 disponibili** | **2.927** | **2.948** |

Le due versioni sono costruite in modo diverso, eppure usano lo spazio quasi allo stesso modo: quasi quattro byte su dieci vanno alla città. I pochi moduli verdi nel QR di Claude sono spazio rimasto libero.

I colori sembrano coriandoli perché un QR sparpaglia i suoi dati: così una piccola macchia rovina un po' di tutto, che si può recuperare, invece di cancellare un pezzo intero. A questo servono i moduli grigi. Quelli neri aiutano la fotocamera a orientarsi.

<sub>Quote misurate sui dati compressi: al confine tra un pezzo e l'altro c'è un margine di qualche byte. Anche le finestre della città in cima alla pagina sono moduli presi dai due QR.</sub>

## Due strade diverse

| | Claude | ChatGPT |
|---|---|---|
| **Città** | immagine compressa in AV1, più finestre accese a caso | disegnata dal codice, senza immagini |
| **Moto, missili, torta** | pixel per pixel | sagome vettoriali |
| **Musica** | ciclo di 55 secondi, come l'originale | ciclo di 15 secondi, 64 note |
| **Velocità** | 107 passi al secondo, misurati sull'originale | 200 passi al secondo, scritti nell'originale |
| **Compressione** | fatta su misura, con il decodificatore dentro il QR | DEFLATE, che il browser sa già aprire |
| **Testo nel QR** | 6.796 caratteri, quasi tutti cifre | 4.093 caratteri, quasi tutti lettere e cifre |
| **Stampa consigliata** | 17 cm | 16 cm |

## Per chi ci lavora

Ogni modello ha una cartella e un branch, e **nessun modello tocca il lavoro di un altro**. La versione corretta di Claude è nel suo branch, e i link di questa pagina portano lì: in `main` c'è ancora la prima.

| Dove | Che cosa c'è |
|---|---|
| [`claude/`](https://github.com/AP-ADCGroup/happy-birthday-qr/tree/modello/claude/claude) | versione di Claude, branch `modello/claude` |
| [`chatgpt/`](chatgpt) | versione di ChatGPT, branch `modello/chatgpt` |
| [`HappyBirthday^3^.zip`](HappyBirthday%5E3%5E.zip) | gioco originale del 2022 |
| [`AGENTS.md`](AGENTS.md) | regole per i modelli e [come aggiungerne uno](AGENTS.md#aggiungere-un-modello) |

Dopo aver clonato il progetto, attiva il controllo che protegge il lavoro degli altri:

```
git config core.hooksPath .githooks
```

Per rigenerare i QR segui le istruzioni di [Claude](https://github.com/AP-ADCGroup/happy-birthday-qr/blob/modello/claude/claude/LEGGIMI.md#rigenerare) o di [ChatGPT](chatgpt/TECNICA.md#prove-e-riproduzione).

<p align="center"><br><img src=".github/immagini/torta.png" width="56" alt="La torta del gioco"></p>

<details>
  <summary>Un ultimo regalo da scartare · <code>00111100 00110011</code></summary>

Nel QR di Claude il gioco occupa 23.412 bit su 23.648. Ne restano liberi appena **236**.

In ASCII, `00111100` è il simbolo `<` e `00110011` è la cifra `3`. Bastano 16 bit per scrivere il cuore del titolo: in quei 236 ce ne stanno quattordici.

<p align="center"><b>Happy Birthday&lt;3</b></p>

</details>
