// Happy Birthday<3 - il regalo del 2022, ricostruito per stare per intero in un QR.
// Sorgente leggibile: build.mjs lo minimizza, lo comprime e lo mette nel QR.
// Dal mini-decoder (src/avvio.js) arrivano gia' pronti:
//   c = canvas   D(...contesti) = legge un bit   X = dati ancora da leggere   H = intestazione AVIF
({ sin, exp, random, sign } = Math);
c.width = 780;
c.height = 400;
c.style = "width:100%;touch-action:none";
c.before(document.title = "Happy Birthday<3");
w = c.getContext("2d");

// ---- Tavola 900x600: sfondo (y 0), strada (y 300), moto (y 400), missile (y 452), torta (y 487)
q = (s = new OffscreenCanvas(900, 600)).getContext("2d");

// Sprite: 100x137 pixel a 8 colori, identici a quelli che pygame disegnava
for (M = [], i = 0; i < 13700; M[i++] = j) {
  for (j = 1; j < 8;)
    j += j + D([j, M[i - 100]], [j, M[i - 1], M.slice(i - 100, i - 98)], [j, M.slice(-2), M.slice(i - 101, i - 97), M[i - 200]]);
  q.fillStyle = "#" + "0000,000,ca8,fc6,c86,cff,f79,f97".split(",")[j - 8];
  q.fillRect(i % 100, 400 + i / 100 | 0, 1, 1);
}

// ---- Musica: Happy Birthday a 126 BPM (2.1 battiti/s), sintetizzata nota per nota in un ciclo di 55.275 s
r = 24e3;
d = (B = (A = new AudioContext).createBuffer(1, 55.275 * r, r)).getChannelData(0);
L = (b, l, f) => { for (i = 0; i < l * r;) d[(b / 2.1 + .5) * r + i | 0] += f(i++ / r) || 0; };
P = e => 2 ** (parseInt(e, 36) / 12);                   // un carattere = un semitono sopra il do ('.' = nota tenuta)
for (j = 0; j < 96; j++)
  k = (j >> 2) % 12,                                    // 12 frasi: le 8 del tema, poi si ripete la seconda meta'
  k -= k > 7 && 4,
  n = P("00205.4.00207.5.00c95542aa957.5."[k * 4 + j % 4]),
  m = P("5500005555aa5055"[k * 2 + (j % 4 > 1)]),
  L(7 + j - [0, .25, 1, .5][j % 4], .36, t => sin((a = t * 3288 * n) + sin(a) * .9) / 6),
  j % 48 < 44 && L(8.5 + j, .23, t => (t * 65.4 * m % 1 - .5) * .2);
for (i = 0; i < d.length; i++) d[i] += .35 * d[i - r * .357 | 0] || 0;        // eco
for (j = 0; j < 401; j++)                                                    // hat, rullante, cassa
  k = j % 8 == 4,
  L(j / 4, .2, t => (a = exp(-20 * t)) * ((random() - .5) * ((j % 4 - 2 ? .04 : .1) * a * a + k) + k * sin(t * 2161) / 4 + !(j % 4) * sin(60 * a ** 3 - 340 * t)));
with (A.createBufferSource()) buffer = B, loop = 1, connect(A.destination), start();

// ---- Regole di main.py
I = _ => { x = 1; y = 250; z = 0; O = []; };                                 // init()
V = (e, l, h, x, y) => w.drawImage(s, 0, e, l, h, x, y, l, h);
K = [T = 0];
F = t => {
  for (requestAnimationFrame(F); T < t; T += 9.3)                            // 107 passi al secondo, come misurato
    y > 300 || (
      z = z < -117 ? 0 : z - 3,
      x += ~~K[39] - ~~K[37],
      y += ~~K[40] - ~~K[38],
      O.map(o => o[0] -= 3),
      O[0]?.[0] > 149 || O.unshift([800 + random() * 151 | 0, 173 + random() * 51 | 0])      // nuova coppia (173 = 150 + 23 righe vuote sopra il missile)
    );
  y > 300 || (                                                              // caduta = immagine ferma fino a SPAZIO
    V(0, 780, 300, 0, 0),
    O.map(o => { V(452, 80, 35, o[0], o[1]); V(452, 80, 35, o[0] + 150, o[1] + 25); }),
    V(400, 100, 52, x, y),
    V(300, 900, 100, z, 300),
    V(487, 50, 50, 690, 320)
  );
};

// ---- Sfondo AV1 + finestre accese, e strada con la sua grana
for (M = [], a = []; X; X >>= 64n) a.push(X);
createImageBitmap(new Blob([H, BigUint64Array.from(a)])).then(b => {
  q.drawImage(b, 0, 0, 780, 300);
  a = q.getImageData(0, 0, 900, 400);
  for (i = 0; i < 144e4; i++)
    j = i % 4,
    x = (i >> 2) % 900,
    y = (i / 3600 | 0) - 300,
    j || (k = random()),
    a.data[i] = j > 2 ? 255 :
      y < 0 ? a.data[i] * (y < (x > 715 ? -175 : -255) ? 1 :                   // cielo: resta com'e'; palazzi: finestre 4x3 accese a caso
        .85 + (y % 3 && x % 4 && (M[(x >> 2) - (y / 3 | 0) * 999] ||= random()) ** (4 + j))) :
      y > 58 & y < 63 & x < 560 ? [239, 213, 148][j] : 171 - 12 * (y < 40) * sin(y / 5.4 - .5) + k * 40 + (j != 1) * 5;
  q.putImageData(a, 0, 0);
  q.font = "bold 14px Arial";                                               // le due insegne che si leggevano meglio
  q.fillStyle = "#dff";
  q.fillText("softsys", 120, 67);
  q.rotate(-1.57);
  q.fillText("DATA INC", -122, 280);
  I();
  F(0);
});

// ---- Comandi: frecce e SPAZIO come nell'originale; col dito si trascina nella direzione voluta, un tocco = SPAZIO
onkeydown = onkeyup = e => { K[e.keyCode] = e.type < "keyf"; A.resume(); K[32] & y > 300 && I(); };
onpointerdown = e => { u = e.x; v = e.y; y > 300 && I(); };
onpointermove = e => { e.buttons && (K[39] = sign((e.x - u) / 30 | 0), K[40] = sign((e.y - v) / 30 | 0)); };
onpointerup = e => { K = []; A.resume(); c.requestFullscreen().then(e => screen.orientation.lock("landscape")); };
