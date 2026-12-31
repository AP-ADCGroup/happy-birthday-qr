"""Colora i moduli del QR in base al pezzo di gioco che contengono e conta i byte di ogni pezzo.
Uso: python strumenti/mappa-colori.py   -> qr/mappa-colori.png e la tabella del README (serve Node; prima vanno eseguiti build.mjs e genera_qr.py)"""
import json, math, pathlib, subprocess
import numpy as np, segno, zxingcpp
from PIL import Image
from segno import consts

QUI = pathlib.Path(__file__).resolve().parent.parent; Q = QUI / 'qr'
COLORI = dict(citta=(122, 92, 240), sagome=(240, 112, 28), musica=(26, 143, 224), regole=(211, 154, 0), avvio=(216, 30, 91), libero=(38, 166, 114), correzione=(154, 160, 173), guida=(22, 19, 31))
NOMI = dict(citta='Citta\' e strada', sagome='Moto, missili e torta', musica='Musica', regole='Regole e comandi', avvio='Avvio e decompressione', libero='Libero')

# ---- quanti bit costa ogni carattere del codice, con lo stesso compressore del QR
costi = json.loads(subprocess.run(['node', '--input-type=module', '-e', '''import fs from 'fs'; import { Codificatore } from './strumenti/cm.mjs'; const t = fs.readFileSync('sviluppo/codice-compresso.txt', 'latin1'), c = new Codificatore(); let s = '', prima = 0; const r = [];
for (const h of t) { c.simbolo(h.charCodeAt(), 7, j => [0, 1, 2, 3, 4].map(n => [j, s.slice(s.length - Math.min(n, s.length))])); s += h; r.push(c.bit - prima); prima = c.bit } console.log(JSON.stringify(r))'''], cwd=QUI, capture_output=True, text=True, check=True).stdout)
testo = (QUI / 'sviluppo/codice-compresso.txt').read_bytes().decode('latin1'); M = json.loads((Q / 'misure.json').read_text('utf8')); seg = json.loads((Q / 'segmenti.json').read_text('utf8')); assert len(costi) == len(testo)
# ---- a quale pezzo appartiene ogni tratto del codice: si riconoscono dai punti in cui cominciano, nell'ordine del sorgente
TRATTI = [('H="', 'citta'), ('({sin', 'regole'), ('s=c.cloneNode', 'regole'), ('E=[],C=0;C<13700', 'sagome'), ('try{', 'musica'), ('I=H=>', 'regole'), ('E=[],r=[];X;', 'citta'), ('onkeydown=', 'regole')]
inizi = [(testo.index(a), p) for a, p in TRATTI]; assert inizi == sorted(inizi, key=lambda x: x[0]), 'il codice minimizzato ha cambiato ordine: aggiornare TRATTI'
pezzo = [next(p for i, p in reversed(inizi) if i <= n) for n in range(len(testo))]

# ---- le cifre sono un numero solo: dalla cifra piu' alta alla piu' bassa ci sono immagine, sagome, codice (dall'ultimo carattere al primo) e decodificatore
avvio = M['avvio_byte'] * 8 - 8 * M['caratteri_in_chiaro']; strati = [('citta', M['coda_grezza_byte'] * 8), ('sagome', M['sprite_compressi_byte'] * 8), *zip(reversed(pezzo), reversed(costi)), ('avvio', avvio)]
cifre = seg[1][1]; bit_cifre = math.ceil(len(cifre) * 10 / 3); k = bit_cifre / sum(b for _, b in strati)
flusso = [('avvio', 20 + 8 * len(seg[0][1]) + 18), *((p, b * k) for p, b in strati), ('avvio', 20 + 8 * len(seg[2][1]))]
usati = sum(b for _, b in flusso); assert abs(usati - M['bit_usati']) < 2, (usati, M['bit_usati']); flusso.append(('libero', 2956 * 8 - usati))
byte = np.zeros(2956, dtype=object); fine = np.cumsum([b for _, b in flusso]); j = 0
for n in range(2956):                                                          # il pezzo che sta a meta' di ogni byte
    while fine[j] < n * 8 + 4: j += 1
    byte[n] = flusso[j][0]

# ---- dove finisce ogni byte: 25 blocchi alternati (19 da 118 e 6 da 119 byte), poi 30 byte di correzione per blocco; i moduli si riempiono a zig-zag da destra
blocchi = [118] * 19 + [119] * 6; via = np.cumsum([0, *blocchi]); ordine = [byte[via[b] + i] for i in range(119) for b in range(25) if i < blocchi[b]] + ['correzione'] * 750
qr = segno.make([(d, {'byte': consts.MODE_BYTE, 'numeric': consts.MODE_NUMERIC}[m], None) for m, d in seg], error='l', boost_error=False, micro=False, mask=json.loads((Q / 'qr.json').read_text('utf8'))['maschera'])
Q1 = np.array(qr.matrix, dtype=bool); n = len(Q1); g = np.zeros((n, n), bool)      # g = moduli di guida: angoli, formato, versione, righe tratteggiate e quadratini di allineamento
g[:9, :9] = g[:9, -8:] = g[-8:, :9] = g[6] = g[:, 6] = g[:6, -11:] = g[-11:, :6] = True; centri = (6, 30, 58, 86, 114, 142, 170)
for a in centri:
    for b in centri:
        if (a, b) not in ((6, 6), (6, 170), (170, 6)): g[a - 2:a + 3, b - 2:b + 3] = True
posti = []
for passo, c in enumerate(range(n - 1, 0, -2)):
    c -= c <= 6                                                                # la colonna 6 e' una riga tratteggiata: si salta
    for r in (range(n - 1, -1, -1) if passo % 2 == 0 else range(n)): posti += [(r, x) for x in (c, c - 1) if not g[r, x]]
assert len(posti) == 8 * len(ordine) == 29648
im = np.full((n + 8, n + 8, 3), 255, np.uint8); im[4:-4, 4:-4][Q1 & g] = COLORI['guida']
for i, (r, x) in enumerate(posti):
    if Q1[r, x]: im[r + 4, x + 4] = COLORI[ordine[i // 8]]
im = Image.fromarray(im).resize(((n + 8) * 4,) * 2, Image.NEAREST); im = im.quantize(16, dither=Image.Dither.NONE); im.save(Q / 'mappa-colori.png', optimize=True)
assert zxingcpp.read_barcodes(np.array(im.convert('L')))[0].text == ''.join(d for _, d in seg), 'la mappa a colori non si legge piu\''
somma = {p: sum(b for q, b in flusso if q == p) / 8 for p in NOMI}
for p, nome in NOMI.items(): print(f'{nome:24} {somma[p]:7.0f} byte')
print(f"{'Totale usato':24} {usati / 8:7.0f} byte su 2956 | la mappa a colori si legge ancora")
