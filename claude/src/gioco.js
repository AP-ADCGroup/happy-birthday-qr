// Happy Birthday<3 - il regalo del 2022, ricostruito per stare per intero in un QR.
// Sorgente leggibile: build.mjs lo minimizza, lo comprime e lo mette nel QR.
// I nomi delle variabili sembrano a caso ma non lo sono: strumenti/nomi.mjs ha scelto quelli che si comprimono meglio.
// Dal mini-decoder (src/avvio.js) arrivano gia' pronti:
//   c = canvas   D(...contesti) = legge un bit   X = dati ancora da leggere   H = intestazione AVIF
({ sin, exp, random, sign } = Math);
s = c.cloneNode();                                      // la tavola dei disegni e' una seconda tela: una OffscreenCanvas su iPhone chiederebbe iOS 16.4
s.width = 900;
s.height = 600;
c.width = 780;
c.height = 400;
// la scena riempie lo schermo senza deformarsi: il dito guida da quasi ovunque, e su iPhone, dove lo schermo intero manca, si vede quasi tutta.
// Senza user-select, su iPhone una pressione lunga farebbe comparire la lente di selezione del testo e toglierebbe il dito al gioco
c.style = "width:100%;height:95dvh;object-fit:contain;touch-action:none;-webkit-user-select:none";
c.before(document.title = "Happy Birthday<3");
w = c.getContext("2d");

// ---- Tavola 900x600: sfondo (y 0), strada (y 300), moto (y 400), missile (y 452), torta (y 487)
G = s.getContext("2d");

// Sprite: 100x137 pixel a 8 colori, identici a quelli che pygame disegnava
for (E = [], C = 0; C < 13700; E[C++] = f) {
  for (f = 1; f < 8;)
    f += f + D([f, E[C - 100]], [f, E[C - 1], E.slice(C - 100, C - 98)], [f, E.slice(-2), E.slice(C - 101, C - 97), E[C - 200]]);
  G.fillStyle = "#" + "0000,000,ca8,fc6,c86,cff,f79,f97".split(",")[f - 8];
  G.fillRect(C % 100, 400 + C / 100 | 0, 1, 1);
}

// ---- Musica: Happy Birthday a 126 BPM (2.1 battiti/s), sintetizzata nota per nota in un ciclo di 55.275 s
try {
  t = 24e3;
  d = (B = (A = new AudioContext).createBuffer(1, 55.275 * t, t)).getChannelData(0);
  a = (y, f, p) => { for (C = 0; C < f * t;) d[(y / 2.1 + .5) * t + C | 0] += p(C++ / t) || 0; };
  n = s => 2 ** (parseInt(s, 36) / 12);                   // un carattere = un semitono sopra il do ('.' = nota tenuta)
  for (f = 0; f < 96; f++)
    e = (f >> 2) % 12,                                    // 12 frasi: le 8 del tema, poi si ripete la seconda meta'
    e -= e > 7 && 4,
    m = n("00205.4.00207.5.00c95542aa957.5."[e * 4 + f % 4]),
    o = n("5500005555aa5055"[e * 2 + (f % 4 > 1)]),
    a(7 + f - [0, .25, 1, .5][f % 4], f % 4 - 1 ? .36 : .12, d => sin((r = d * 3288 * m) + sin(r) * .9) / 6),      // la seconda nota della frase e' breve: finisce quando comincia la terza
    f % 48 < 44 && a(8.5 + f, .23, d => (d * 65.4 * o % 1 - .5) * .2);
  for (C = 0; C < d.length; C++) d[C] += .35 * d[C - t * .357 | 0] || 0;        // eco
  for (f = 0; f < 401; f++)                                                    // hat, rullante, cassa
    e = f % 8 == 4,
    a(f / 4, .2, d => (r = exp(-20 * d)) * ((random() - .5) * ((f % 4 - 2 ? .04 : .1) * r * r + e) + e * sin(d * 2161) / 4 + !(f % 4) * sin(60 * r ** 3 - 340 * d)));
  with (A.createBufferSource()) buffer = B, loop = 1, connect(A.destination), start();
  navigator.audioSession.type = "playback";                 // solo iPhone (iOS 16.4): la musica si sente anche con il telefono in silenzioso
} catch { }                                              // senza audio (iPhone in modalita' di isolamento) si gioca lo stesso

// ---- Regole di main.py
I = H => { x = 1; y = 250; z = 0; O = []; };                                 // init()
N = (z, x, y, f, p) => w.drawImage(s, 0, z, x, y, f, p, x, y);
K = [T = 0];
F = H => {
  for (requestAnimationFrame(F); T < H; T += 9.3)                            // 107 passi al secondo, come misurato
    y > 300 || (
      z = z < -117 ? 0 : z - 3,
      x += ~~K[39] - ~~K[37],
      y += ~~K[40] - ~~K[38],
      O[0]?.[0] > 149 || O.unshift([800 + random() * 151 | 0, 173 + random() * 51 | 0]),     // nuova coppia (173 = 150 + 23 righe vuote sopra il missile), poi si muove tutto: stesso ordine di main.py
      O.map(s => s[0] -= 3)
    );
  y > 300 || (                                                              // caduta = immagine ferma fino a SPAZIO
    N(0, 780, 300, 0, 0),
    O.map(s => { N(452, 80, 35, s[0], s[1]); N(452, 80, 35, s[0] + 150, s[1] + 25); }),
    N(400, 100, 52, x, y),
    N(300, 900, 100, z, 300),
    N(487, 50, 50, 690, 320)
  );
};

// ---- Sfondo AV1 + finestre accese, e strada con la sua grana. Con finally la partita comincia anche se il browser rifiuta l'immagine: la citta' resta una sfumatura blu con le finestre accese
for (E = [], r = []; X; X >>= 64n) r.push(X);
createImageBitmap(new Blob([H, BigUint64Array.from(r)])).then(s => G.drawImage(s, 0, 0, 780, 300)).finally(s => {
  r = G.getImageData(0, 0, 900, 400);
  for (C = 0; C < 144e4; C++)
    f = C % 4,
    x = (C >> 2) % 900,
    y = (C / 3600 | 0) - 300,
    f || (e = random()),
    r.data[C] = f > 2 ? 255 :
      y < 0 ? (r.data[C] || 80 + 20 * f - 20 * sin(x / 99)) * (y < (x > 715 ? -175 : -255) ? 1 :                   // cielo: resta com'e'; palazzi: finestre 4x3 accese a caso
        .85 + (y % 3 && x % 4 && (E[(x >> 2) - (y / 3 | 0) * 999] ||= random()) ** (4 + f))) :
      y > 58 & y < 63 & x < 560 ? 239 - f * f * 23 : 171 - 12 * (y < 40) * sin(y / 5.4 - .5) + e * 40 + (f != 1) * 5;
  G.putImageData(r, 0, 0);
  G.font = "bold 14px Arial";                                               // le due insegne che si leggevano meglio
  G.fillStyle = "#dff";
  G.fillText("softsys", 120, 67);
  G.rotate(-1.57);
  G.fillText("DATA INC", -122, 280);
  I();
  F(0);
});

// ---- Comandi: frecce e SPAZIO come nell'originale; col dito si trascina nella direzione voluta, un tocco = SPAZIO.
// Il click ripete il rilascio del dito: su iPhone e' il gesto che di sicuro sblocca la musica. pointercancel: e' il telefono ad annullare il gesto
onkeydown = onkeyup = H => { K[H.keyCode] = H.type < "keyf"; K[32] & y > 300 && I(); A.resume(); };
onpointerdown = H => { J = H.x; p = H.y; y > 300 && I(); };
onpointermove = H => { H.buttons && (K[39] = sign((H.x - J) / 30 | 0), K[40] = sign((H.y - p) / 30 | 0)); };
onpointerup = onpointercancel = onclick = H => { K = []; A.resume(); c.requestFullscreen().then(s => screen.orientation.lock("landscape")); };
