// Sceglie per src/gioco.js le lettere delle variabili che il compressore codifica in meno bit: il programma non cambia, cambiano solo i nomi.
// Uso: node strumenti/nomi.mjs [secondi] [seme]   -> riscrive src/gioco.js solo se trova di meglio (poi serve node build.mjs)
import fs from 'fs'; import { minify } from 'terser'; import { PASSO } from './cm.mjs';
export const minimizza = async sorgente => (await minify(sorgente, { ecma: 2020, compress: { passes: 3, unsafe: true, unsafe_arrows: true, booleans_as_integers: true }, mangle: false, format: { quote_style: 0, wrap_func_args: false } })).code.replace(/;$/, '');

// ---- stesso conto dei bit di cm.mjs, con tabelle numeriche: e' 15 volte piu' rapido
const N = 1 << 19, chiave = new Float64Array(N), peso = new Float64Array(N), volte = new Float64Array(N), eta = new Int32Array(N), slot = new Int32Array(5); let giro = 0;
export function costo(t) {
  giro++; let bit = 0; const base = new Float64Array(5);
  for (let p = 0; p < t.length; p++) {
    let q = 0, m = 1; for (let n = 0; n < 5; n++) { base[n] = Math.min(n, p) * 2 ** 35 + q * 128; if (n < p) q += t.charCodeAt(p - 1 - n) * m; m *= 128; }
    const c = t.charCodeAt(p); let j = 1;
    for (let b = 6; b >= 0; b--) {
      let s = 0; for (let n = 0; n < 5; n++) { const k = base[n] + j; let i = Math.imul(k % 4294967291 | 0, 2654435761) >>> 13; while (eta[i] == giro && chiave[i] != k) i = i + 1 & N - 1; if (eta[i] != giro) eta[i] = giro, chiave[i] = k, peso[i] = volte[i] = 0; slot[n] = i; s += peso[i]; }
      const h = 1 / (1 + Math.E ** -s), g = h * 65534 + 1 | 0, v = c >> b & 1; bit -= Math.log2((v ? g : 65536 - g) / 65536);
      for (let n = 0; n < 5; n++) peso[slot[n]] += (v - h) * (PASSO + 1 / ++volte[slot[n]]); j += j + v; } }
  return bit; }

// ---- variabili e parametri, con le posizioni in cui compaiono
const FISSI = new Set('cHXD' + 'Wfghlm' + 'xyzOTKAwFIsdB');   // passati dal caricatore (src/avvio.js), riscritti da lui a ogni bit, o letti dalle prove in stress/ e collaudo.py
function simboli(acorn, t) {
  const S = [], glob = new Map();
  const usa = (nome, pos, pila) => {
    for (let k = pila.length; k--;) { const p = pila[k].par.get(nome); if (p) { p.pos.push(pos); for (let q = k + 1; q < pila.length; q++) pila[q].usa.add(p); return; } }
    if (nome.length > 1) return; if (!glob.has(nome)) { const g = { nome, pos: [], fisso: FISSI.has(nome) }; glob.set(nome, g); S.push(g); } const g = glob.get(nome); g.pos.push(pos); pila.forEach(q => q.usa.add(g)); };
  const vai = (n, pila) => {
    if (n.type == 'ArrowFunctionExpression') { const fn = { par: new Map(), usa: new Set() }; n.params.forEach(p => { const s = { nome: p.name, pos: [p.start], fn }; fn.par.set(p.name, s); S.push(s); }); return vai(n.body, [...pila, fn]); }
    if (n.type == 'Identifier') return usa(n.name, n.start, pila);
    if (n.type == 'MemberExpression') { vai(n.object, pila); return n.computed && vai(n.property, pila); }
    if (n.type == 'Property') return n.shorthand || vai(n.value, pila);
    for (const v of Object.values(n)) (Array.isArray(v) ? v : [v]).forEach(e => e && typeof e.type == 'string' && vai(e, pila)); };
  vai(acorn.parse(t, { ecmaVersion: 'latest', sourceType: 'script' }), []); return S; }
const lecito = (S, s, l) => s.fn ? [...s.fn.par.values(), ...s.fn.usa].every(q => q === s || q.nome != l) : !FISSI.has(l) && S.every(q => q === s || (q.fn ? !(q.fn.usa.has(s) && q.nome == l) : q.nome != l));
const scrivi = (t, S) => { const a = [...t]; S.forEach(s => s.pos.forEach(p => a[p] = s.nome)); return a.join(''); };

if (process.argv[1].endsWith('nomi.mjs')) {
  const acorn = await import('acorn'), qui = new URL('../', import.meta.url), H = fs.readFileSync(new URL('sviluppo/codice-compresso.txt', qui), 'utf8').match(/^H="[^"]*";/)[0], file = new URL('src/gioco.js', qui), sorgente = fs.readFileSync(file, 'utf8');
  const secondi = +process.argv[2] || 50, t = await minimizza(sorgente), S = simboli(acorn, t), liberi = S.filter(s => !s.fisso), vecchi = S.map(s => s.nome), LETTERE = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ_$';
  let r = (+process.argv[3] || 1) * 7919, b = costo(H + t), meglio = b, nomi = vecchi; const prima = b, caso = n => (r = r * 48271 % 2147483647) % n, via = Date.now();
  while (Date.now() - via < secondi * 1e3) {               // ricottura simulata: all'inizio accetta anche qualche passo indietro
    const calore = 6 * (1 - (Date.now() - via) / secondi / 1e3) ** 2, s = liberi[caso(liberi.length)], era = s.nome, l = LETTERE[caso(LETTERE.length)]; if (l == era) continue;
    const q = s.fn ? null : liberi.find(z => !z.fn && z.nome == l);
    if (q) { q.nome = '?'; s.nome = '!'; if (!lecito(S, s, l) || !lecito(S, q, era)) { q.nome = l; s.nome = era; continue; } q.nome = era; } else if (!lecito(S, s, l)) continue;
    s.nome = l; const c = costo(H + scrivi(t, S)); if (c < b || Math.exp((b - c) / (calore + 1e-9)) > caso(1e6) / 1e6) { b = c; if (c < meglio) meglio = c, nomi = S.map(s => s.nome); } else { s.nome = era; if (q) q.nome = l; } }
  // riporta i nomi nel sorgente, commenti compresi, e controlla che il risultato minimizzato sia proprio quello cercato
  S.forEach((s, i) => s.nome = nomi[i]); const voluto = scrivi(t, S), Q = simboli(acorn, sorgente), ordina = A => A.filter(s => s.fn).sort((a, b) => a.pos[0] - b.pos[0]), cambio = new Map(S.flatMap((s, i) => s.fn ? [] : [[vecchi[i], nomi[i]]])), P = ordina(S);
  ordina(Q).forEach((s, i) => s.nome = P[i].nome); Q.filter(s => !s.fn).forEach(s => s.nome = cambio.get(s.nome) ?? s.nome); const nuovo = scrivi(sorgente, Q);
  if (await minimizza(nuovo) != voluto) throw Error('i nomi non tornano: sorgente lasciato com\'era');
  console.log(`da ${Math.round(prima)} a ${Math.round(meglio)} bit`); if (meglio < prima - .5) fs.writeFileSync(file, nuovo);
}
