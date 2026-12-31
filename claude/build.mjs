// Costruisce il payload del QR partendo da src/: minimizza, comprime, impacchetta. Uso: node build.mjs [file .obu]
import fs from 'fs'; import zlib from 'zlib'; import { Codificatore } from './strumenti/cm.mjs'; import { minimizza } from './strumenti/nomi.mjs';
const qui = new URL('.', import.meta.url), leggi = (f, e) => fs.readFileSync(new URL(f, qui), e), scrivi = (f, d) => fs.writeFileSync(new URL(f, qui), d);

// ---- 1. contenitore AVIF ridotto al minimo (testa come testo, coda + dati AV1 come byte grezzi)
const u32 = n => [n >>> 24, n >> 16 & 255, n >> 8 & 255, n & 255], u16 = n => [n >> 8, n & 255], str = s => [...s].map(c => c.charCodeAt());
const box = (t, ...b) => { b = b.flat(); return [...u32(b.length + 8), ...str(t), ...b]; };
export function avif(obu, w, h, av1c) {
  const ispe = box('ispe', u32(0), u32(w), u32(h)), av1C = box('av1C', av1c), pixi = box('pixi', u32(0), [3, 8, 8, 8]), ipma = box('ipma', u32(0), u32(1), u16(1), [3, 1, 2, 0x83]);      // 0x83: av1C e' indispensabile, come chiede la norma
  // marche e pixi: i browser del computer ne fanno a meno, ma la norma li chiede e il lettore di Apple non si puo' provare qui
  const crea = (inizio, zeri) => [...box('ftyp', str('avif'), u32(0), str('avifmif1miaf')), ...box('meta', u32(0),
    box('hdlr', u32(0), u32(0), str('pict'), u32(0), u32(0), u32(0), Array(zeri).fill(0)), box('pitm', u32(0), u16(1)),
    box('iloc', u32(0), [0x44, 0], u16(1), u16(1), u16(0), u16(1), u32(inizio), u32(obu.length)),
    box('iinf', u32(0), u16(1), box('infe', u32(0x2000000), u16(1), u16(0), str('av01'), [0])),
    box('iprp', box('ipco', ispe, pixi, av1C), ipma)), ...u32(obu.length + 8), ...str('mdat')];      // senza la scatola mdat Firefox rifiuta l'immagine
  // la testa finisce in un testo JavaScript: niente byte >= 0x80, a capo, virgolette o barre rovesciate. Qualche zero in piu' nel nome di hdlr sistema le dimensioni
  for (let zeri = 1; zeri < 200; zeri++) {
    const testa = crea(crea(0, zeri).length, zeri), taglio = testa.length - 34, a = testa.slice(0, taglio), b = [...testa.slice(taglio), ...obu];      // la coda, da av1c in poi, contiene byte >= 0x80
    if (!a.some(x => x > 127 || x == 10 || x == 13 || x == 34 || x == 92)) return { testa: String.fromCharCode(...a), coda: b, intero: Uint8Array.from([...a, ...b]) };
  }
  throw Error('nessuna testa AVIF ammessa: il peso o le misure dell\'immagine hanno un byte >= 0x80');
}
const nomeObu = process.argv[2] ?? 'src/sfondo.obu', meta = JSON.parse(leggi(nomeObu.replace(/obu$/, 'json')));
const img = avif([...leggi(nomeObu)], meta.w, meta.h, meta.av1c);

// ---- 2. codice minimizzato
const min = await minimizza(leggi('src/gioco.js', 'utf8'));
const testo = `H="${img.testa}";` + min;
if (/https?:\/\//.test(testo)) throw Error('il testo contiene un indirizzo web');

// ---- 3. compressione: prima il testo, poi gli sprite (stessi contesti usati dal gioco), infine i byte grezzi
const cm = new Codificatore(); let s = '';
for (const ch of testo) { cm.simbolo(ch.charCodeAt(), 7, j => [0, 1, 2, 3, 4].map(n => [j, s.slice(s.length - Math.min(n, s.length))])); s += ch; }
const bitTesto = cm.bit, F = JSON.parse(leggi('src/sprite.json')), M = [];
F.forEach((v, i) => M[i] = cm.simbolo(v, 3, j => [[j, M[i - 100]], [j, M[i - 1], M.slice(i - 100, i - 98)], [j, M.slice(-2), M.slice(i - 101, i - 97), M[i - 200]]]));
const bitSprite = cm.bit - bitTesto; let grezzi = 0n; [...img.coda].reverse().forEach(b => grezzi = grezzi << 8n | BigInt(b));
let X = cm.chiudi(grezzi);

// ---- 4. payload: in chiaro restano solo la pagina e il primo stadio, che ricava dalle cifre il decodificatore (src/avvio.js, in base 94) e lo esegue
const avvio = leggi('src/avvio.js', 'utf8').trim().replace('FINE', testo.length - 1);
if (/[^!-~]/.test(avvio)) throw Error('src/avvio.js: solo caratteri ASCII visibili');
for (const c of [...avvio].reverse()) X = X * 94n + BigInt(c.charCodeAt() - 33);
const seg = [['byte', 'data:text/html,%3Ccanvas/id=c%3E%3Cscript%3EX='], ['numeric', X.toString()], ['byte', `n;with(String)S=fromCharCode;for(s=S(),i=${avvio.length};i--;)s+=S(33+Number(X-94n*(X/=94n)));eval(s)%3C/script/@%3E`]];
const payload = seg.map(x => x[1]).join(''), chiaro = seg[0][1] + seg[2][1], bit = seg.reduce((t, [m, d]) => t + (m == 'byte' ? 4 + 16 + 8 * d.length : 4 + 14 + Math.ceil(d.length * 10 / 3)), 0), MAX = 2956 * 8;
// Regole del testo. E' un indirizzo valido cosi' com'e', e nessuna app deve correggerlo: su iPhone "Apri URL", da sola, rifiuta uno spazio davanti e, prima di iOS 17, i caratteri come < > (qui %3C %3E).
// Nessun punto: iOS cerca nomi di siti nei testi. Sotto i 4.000 caratteri la Fotocamera dell'iPhone lo rifiuta senza farlo copiare. La '@' serve alla fotocamera Samsung
if (!/^data:text\/html,([\w,;:=()+*\/@-]|%[0-9A-F]{2})*$/.test(payload) || !/@/.test(chiaro) || payload.length <= 4000) throw Error('il testo non rispetta le regole: ' + chiaro);
if (bit > MAX) throw Error(`troppo grande: ${bit} bit su ${MAX}`);
fs.mkdirSync(new URL('qr/', qui), { recursive: true });
scrivi('qr/payload.txt', payload); scrivi('qr/segmenti.json', JSON.stringify(seg)); scrivi('sviluppo/codice-compresso.txt', testo); scrivi('sviluppo/sfondo.avif', img.intero);
// ---- 5. versione di sviluppo: esegue src/gioco.js leggibile, con sprite e immagine in chiaro (doppio clic per aprirla)
scrivi('sviluppo/gioco-sviluppo.html', `<!doctype html><meta charset=utf-8><canvas id=c></canvas><script>
// al posto del decodificatore: D() restituisce i bit degli sprite nell'ordine in cui il gioco li chiede
F=${JSON.stringify(F)};n_bit=0;D=()=>F[n_bit/3|0]>>2-n_bit++%3&1;
H=${JSON.stringify(img.testa)};X=${grezzi}n;
</script><script src="../src/gioco.js"></script>`);
const r = { caratteri_payload: payload.length, codice_minimizzato_byte: min.length, codice_deflate_byte: zlib.deflateRawSync(min, { level: 9 }).length, testo_compresso_byte: +(bitTesto / 8).toFixed(1), sprite_compressi_byte: +(bitSprite / 8).toFixed(1), immagine_av1_byte: meta.byte ?? leggi(nomeObu).length, coda_grezza_byte: img.coda.length, avvio_byte: +(chiaro.length + avvio.length * Math.log2(94) / 8).toFixed(1), caratteri_in_chiaro: chiaro.length, bit_usati: bit, bit_massimi_v40L: MAX, uso: (bit / MAX * 100).toFixed(2) + '%', byte_liberi: Math.floor((MAX - bit) / 8) };
scrivi('qr/misure.json', JSON.stringify(r, null, 1)); console.log(r);
