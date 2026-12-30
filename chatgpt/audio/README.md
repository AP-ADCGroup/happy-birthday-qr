# Il suono del regalo

Il QR conserva una **riduzione strumentale di 15,238 s** tratta da `song.mp3`. Parte alla prima interazione e si ripete anche durante l'attesa di un riavvio. Riproduce il primo giro della melodia, con note del basso e colpi intercalati. Il file originale durava 55,275 s e comprendeva introduzione ritmica, accompagnamento polifonico, riprese, variazioni ed effetti. Il piccolo sintetizzatore riproduce solo una selezione di quei suoni in mono. L'MP3 completo occuperebbe circa 599 volte la capacità in byte di un QR 40-L.

## Origine dei dati

Il brano proviene esclusivamente dal backup fornito. Il file estratto in memoria dallo ZIP e il file nella cartella originale hanno lo stesso SHA-256, `3fdc4d63fe05feced9fc27aa817e56279291767b06c94bde5eab46879eb19bea`. Il decoder legge 1.768.803 byte MP3 stereo, 2.437.632 frame a 44.100 Hz. Nessun recupero di note o registrazioni da altre fonti.

1. Per l'analisi si decodifica l'audio in mono a 16 kHz. Una finestra di Hann da 64 ms avanza di 5 ms. L'incremento positivo delle ampiezze nelle bande spettrali evidenzia gli attacchi. L'autocorrelazione fornisce una prima stima del periodo.
2. Sui 64 attacchi ritmici della prima frase, la retta di regressione dà **125,990 BPM** e uno scarto quadratico medio di 3,33 ms. La stima del primo attacco è 3,827 s. Per l'analisi delle altezze si parte a 3,831 s, appena dopo il transitorio. Si quantizza a 126 BPM. Il segmento rappresentato finisce a circa 19,069 s.
3. Si esaminano i primi 200 ms di ogni ottavo con finestra di Hann e FFT con riempimento a zero fino a 16.384 punti. Dopo l'ascolto e l'ispezione dei picchi si sceglie **un solo picco per ottavo** tra i sei più forti da circa 40 Hz a 4 kHz. La selezione manuale dei ranghi è conservata in `PICKS`. Il programma ricava la frequenza e il semitono più vicino dal segnale. La tabella contiene 25 attacchi di melodia, 31 note di basso e 8 pulsazioni. Per il basso si privilegia spesso la seconda armonica, più udibile su un piccolo altoparlante. I colpi sono approssimati con un tono grave intorno a 69 Hz.
4. `misure.csv` elenca per ogni ottavo tempo, parte, rango, frequenza rilevata, nota arrotondata, carattere e frequenza di sintesi. La frequenza di un picco non identifica necessariamente la fondamentale di uno strumento. Questa è una trascrizione guidata all'ascolto, con controllo numerico dei picchi selezionati.

## Come si riproduce

`musica.js` contiene sia la tabella di 64 caratteri ASCII, codificati con il numero MIDI più 5, sia il sintetizzatore. L'offset mantiene il testo stampabile. Il fattore angolare è approssimato a `0.004581`, da `2π × 440 / 8400 / 2^((69 + 5)/12)`. Il programma costruisce un solo buffer mono di 128.000 campioni a 8.400 Hz. Ogni ottavo occupa esattamente 2.000 campioni. Ogni attacco risuona per 4.000 campioni con decadimento esponenziale e si sovrappone al successivo. La modulazione di fase arricchisce la sinusoide di armoniche. Il resto della coda dell'ultimo suono rientra all'inizio del buffer tramite l'indice circolare.

La funzione creata dal gioco è equivalente alla seguente versione estesa. L'API Web Audio riceve un buffer generato localmente e lo ripete. Il primo gesto dell'utente abilita il suono. La funzione si disattiva dopo il primo richiamo per evitare di sovrapporre più riproduzioni.

```js
let avvia = () => {
    avvia = () => {}
    const contesto = new AudioContext()
    const audio = contesto.createBuffer(1, 128000, 8400)
    const campioni = audio.getChannelData(0)
    const eventi = 'MMO:0M*:R:Q575*5MMO57M*5T5R:2:5:MMY:0V*:R:Q35O*3WWV:*R55T5R:*:*:'
    for (let i = 63; i >= 0; --i) {
        const frequenza = 0.004581 * 2 ** (eventi.charCodeAt(i) / 12)
        for (let j = 3999; j >= 0; --j) {
            const fase = j * frequenza
            const segnale = Math.sin(fase + Math.sin(fase))
            campioni[(2000 * i + j) % 128000] += 0.2 * segnale * 0.9993 ** j
        }
    }
    const lettore = contesto.createBufferSource()
    lettore.buffer = audio
    lettore.loop = true
    lettore.connect(contesto.destination)
    lettore.start()
}
```

## Ripetere il controllo musicale

Solo per rifare la misura sull'originale servono Python, `numpy==2.6.0`, `miniaudio==1.73` e l'MP3 o il suo ZIP. Dalla cartella principale del progetto si può eseguire uno dei due comandi.

```powershell
python audio/analizza.py
python audio/analizza.py "percorso/song.mp3"
```

Senza argomento, il programma cerca `HappyBirthday^3^.zip` nella cartella superiore al progetto. Controlla l'hash del file musicale, estrae di nuovo i 64 valori, li confronta con quelli del sintetizzatore e riscrive `misure.csv` solo se coincidono. Il test eseguito ha confermato 64 valori su 64. La sola funzione JavaScript occupa 360 byte, di cui 64 per la tabella e 296 per la sintesi e l'avvio. Con DEFLATE raw zlib a livello 9, isolata dal resto del gioco, occupa 281 byte. La compressione congiunta produce una misura diversa.

Ho confrontato all'ascolto la sorgente e il segnale calcolato. Una prova numerica della funzione in Node con un buffer Float32 e un sostituto dell'interfaccia Web Audio ha misurato un picco di 0,24759 e un valore RMS di 0,06801. Due richiami hanno creato un solo contesto simulato. Questa misura riguarda il buffer prima della riproduzione, senza prova su altoparlanti del telefono.
