// Sceglie 0/1 per i pixel di bordo ambigui in modo da ridurre i bit. Uso: node ottimizza-sprite.mjs
import fs from 'fs'; import { Codificatore } from './cm.mjs';
const u = f => new URL('../src/' + f, import.meta.url), F = JSON.parse(fs.readFileSync(u('sprite.json'))), B = JSON.parse(fs.readFileSync(u('sprite-bordi.json')));
const costo = () => { const c = new Codificatore, M = []; F.forEach((v, i) => M[i] = c.simbolo(v, 3, j => [[j, M[i - 100]], [j, M[i - 1], M.slice(i - 100, i - 98)], [j, M.slice(-2), M.slice(i - 101, i - 97), M[i - 200]]])); return c.bit; };
let b = costo(), n = 0; const b0 = b;
for (const i of B) { F[i] ^= 1; const c = costo(); if (c < b) b = c, n++; else F[i] ^= 1; }
console.log('byte', (b0 / 8).toFixed(1), '->', (b / 8).toFixed(1), 'pixel cambiati', n); fs.writeFileSync(u('sprite.json'), JSON.stringify(F));
