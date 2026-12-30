// Compressore "context mixing" minimale: ogni bit e' previsto sommando i pesi (logit) dei contesti attivi,
// che imparano con un passo di discesa del gradiente. Il flusso e' un solo BigInt (rANS senza rinormalizzazione).
// passo di apprendimento: PASSO + 1/(volte in cui il contesto e' gia' comparso)
export const PASSO = 0.3;
export class Codificatore {
  constructor() { this.W = new Map(); this.C = new Map(); this.passi = []; this.bit = 0; }
  // stessa matematica di D() in src/avvio.js; b = bit vero
  D(b, contesti) {
    let p = 0;
    const k = contesti.map(String);
    for (const e of k) p += this.W.get(e) ?? (this.W.set(e, 0), 0);
    const h = 1 / (1 + Math.E ** -p);                  // probabilita' che il bit sia 1
    p = (h * 65534 + 1) | 0;                           // la stessa come intero a 16 bit, per il codificatore
    this.passi.push(b ? [0, p] : [p, 65536 - p]);
    this.bit -= Math.log2((b ? p : 65536 - p) / 65536);
    for (const e of k) {
      const n = (this.C.get(e) ?? 0) + 1; this.C.set(e, n);
      this.W.set(e, this.W.get(e) + (b - h) * (PASSO + 1 / n));
    }
    return b;
  }
  simbolo(v, bit, contesti) {                          // simbolo di n bit, dal piu' significativo
    let j = 1;
    for (let n = bit; n--;) { const b = (v >> n) & 1; this.D(b, contesti(j)); j += j + b; }
    return j;
  }
  // chiude il flusso: X iniziale = dati grezzi, poi i passi in ordine inverso
  chiudi(grezzi = 0n) {
    let X = grezzi;
    for (let i = this.passi.length; i--;) {
      const [c, f] = this.passi[i].map(BigInt);
      X = ((X / f) << 16n) + (X % f) + c;
    }
    return X;
  }
}
