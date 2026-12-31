# Dal payload alla carta

`HappyBirthday.png` e `HappyBirthday.svg` rappresentano lo stesso simbolo. Basta stampare **uno dei due** in nero su carta bianca opaca, senza tagliare il bordo bianco. Nel formato 40-L la misura prevista è **16 cm per lato** compreso il bordo. Un foglio A4 è sufficiente. Se possibile usa la dimensione originale, disattiva l'adattamento automatico e misura con un righello.

Il QR 40 contiene 177 × 177 moduli. Aggiungendo sei moduli bianchi per lato si arriva a 189 × 189. Un modulo misura circa 0,847 mm, cioè 20 punti a 600 dpi e 10 a 300 dpi. Ne risulta un PNG da 3.780 × 3.780 pixel e un disegno vettoriale da 160,02 mm. La misura consigliata resta da verificare su carta.

Su [Android](README.md#su-android) scansiona il QR, copia tutto il testo e incollalo nella barra degli indirizzi di Firefox o Edge. Evita Chrome. Su [iPhone](README.md#su-iphone-con-comandi-rapidi) avvia la scansione da Comandi Rapidi. La procedura ha funzionato su iPhone 11.

Inquadra il foglio in luce diffusa. Tieni il telefono parallelo, con il quadrato ben a fuoco e il margine bianco interamente visibile. Avvicinati abbastanza da occupare gran parte dell'inquadratura. Se il lettore rileva il codice ma mostra solo testo, la parte ottica è riuscita. L'interpretazione del testo e l'apertura del gioco dipendono dal lettore e dal browser.

## Riproduzione e recupero

Esegui i comandi nella cartella del progetto con Python e le dipendenze di sviluppo installate.

| Comando | Risultato |
|---|---|
| `python qr.py` | Legge i byte di `payload.txt`, genera entrambe le immagini, le verifica e scrive `decoded.txt` e `qr-report.json`. |
| `python qr.py verify` | Verifica le immagini su disco e aggiorna i due risultati. Non rigenera il simbolo. |
| `python qr.py decode` | Recupera `decoded.txt` e `gioca.html` da `HappyBirthday.png` con Pillow e ZXing-C++. Funziona anche se mancano sorgenti del gioco, payload, SVG e generatore Segno. |

Il rapporto riporta gli hash SHA-256 dei file, i segmenti, il numero di bit, la maschera letta, le versioni delle librerie e ciascun risultato. Il confronto controlla i byte, compresi eventuali spazi, senza normalizzazione. `exact_text` controlla anche la rappresentazione testuale prodotta da ZXing-C++.

## Come leggere la capacità

Il livello L privilegia la capienza. Per la versione 40-L la capacità dati è 23.648 bit, pari a 2.956 parole da 8 bit prima delle intestazioni. In un solo segmento entrano al massimo 2.953 byte, oppure 4.296 caratteri dell'alfabeto QR, oppure 7.089 cifre. I tre massimi sono alternativi.

Con segmenti diversi, `qr.py` cerca il minimo numero di bit con programmazione dinamica. Ad esempio, nella versione 40, un segmento byte costa 20 bit di intestazione più 8 per carattere. Uno alfanumerico ne costa 17 più 11 ogni due caratteri, più 6 se ne resta uno. Uno numerico ne costa 18 più 10 ogni tre cifre, più 4 o 7 per le cifre residue. Il recupero ricompone il testo originario senza separatori aggiunti. Il rapporto calcola la percentuale come `100 × used_bits / capacity_bits`, con le intestazioni incluse. I bit residui servono per terminatore e riempimento. Un payload ASCII misto può così superare 2.953 caratteri senza superare la capacità del QR.

## Che cosa misura il collaudo

Segno crea la matrice. ZXing-C++ la rileva e decodifica senza posizione, versione o contenuto suggeriti. La verifica fallisce se il PNG o l'SVG sono illeggibili, se la rasterizzazione SVG a 600 dpi con resvg differisce anche di un pixel dal PNG o se una lettura restituisce byte diversi. I test su immagini degradate registrano anche le mancate letture.

Oltre alle due letture principali ci sono venti prove sintetiche indipendenti dall'hardware.

| Prova | Condizioni |
|---|---|
| `resize` | Sette riduzioni frontali ideali da 8 a 1 pixel per modulo, con ricampionamento per area. |
| `print300` | Raster a 300 dpi, espansione del nero di un punto per lato e sfocatura gaussiana con σ di 0,8 punti. |
| `mild`, `oblique` | Due prospettive sul raster di stampa, ciascuna a 8, 6, 5, 4, 3 e 2 pixel nominali per modulo. Sfocatura con σ di 0,72 pixel, luce laterale, rumore gaussiano con σ di 4 livelli di grigio, JPEG qualità 85. Seme 2022. |

`exact` indica uguaglianza byte per byte. `unread` indica mancato rilevamento o decodifica. Il conteggio sulle immagini di prova non stima una probabilità di successo su carta. Una riduzione perfettamente allineata può riuscire persino con un pixel per modulo, mentre un'inquadratura obliqua o sfocata può fallire con molti più pixel.

La voce `opencv`, separata dalle 22 prove con ZXing-C++, confronta anche due rilevatori di OpenCV sulla stessa immagine ridotta a 5 pixel per modulo. `QRCodeDetector` e `QRCodeDetectorAruco` localizzano il simbolo in modo diverso. `undetected` significa che il rilevatore non ha individuato il simbolo, `unread` che lo ha individuato senza ricavarne il testo. Anche qui un testo decodificato diverso dall'originale interrompe la verifica.
