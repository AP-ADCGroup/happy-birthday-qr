"""Ricostruisce il QR di prova che corregge il fallimento principale e lo collauda. NON e' il gioco consegnato, che resta com'e'.
Tre differenze: la scatola 'mdat' attorno all'immagine, la partita che comincia anche se il browser rifiuta l'immagine, un'insegna in meno per fare posto.
Uso: python stress/correzione.py   -> stress/versione-di-prova/ e stress/rapporti/correzione.json   (serve Node)"""
import json, pathlib, shutil, subprocess, sys, tempfile
from playwright.sync_api import sync_playwright
from comune import QUI, apri, inizia, salva, scena_visibile, sha, testo_dal_png
from spazio import MASSIMO, bit, copia, node

PROVATO = 'd6c22fa7a2e28dc9'                                                    # inizio dell'impronta del testo provato su un Galaxy A56 vero
CAMBI = {'build.mjs': [("box('iprp', box('ipco', ispe, av1C), ipma))];", "box('iprp', box('ipco', ispe, av1C), ipma)), ...u32(obu.length + 8), ...str('mdat')];"), ('taglio = testa.length - 25;', 'taglio = testa.length - 33;')],
 'src/gioco.js': [(".then(b => {\n  q.drawImage(b, 0, 0, 780, 300);\n", ".then(b => q.drawImage(b, 0, 0, 780, 300)).finally(_ => {\n"), ("y < 0 ? a.data[i] * (y <", "y < 0 ? (a.data[i] || 50) * (y <"), ('  q.rotate(-1.57);\n  q.fillText("DATA INC", -122, 280);\n', '')]}
RIFIUTA = "createImageBitmap = async () => { throw new Error('immagine rifiutata apposta') };"
inizia('correzione'); dove = QUI / 'versione-di-prova'; dove.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory() as t:
    c = pathlib.Path(t) / 'copia'; copia(c)
    for f, coppie in CAMBI.items():
        s = (c / f).read_text('utf8')
        for a, b in coppie: assert s.count(a) == 1, (f, a[:60]); s = s.replace(a, b)
        (c / f).write_text(s, 'utf8', newline='\n')
    node('node', 'build.mjs', cwd=c); subprocess.run([sys.executable, 'genera_qr.py'], cwd=c, check=True, capture_output=True); usati = bit(json.loads((c / 'qr/segmenti.json').read_text('utf8')))
    shutil.copy(c / 'qr/HappyBirthday-QR.png', dove / 'QR-di-prova.png'); shutil.copy(c / 'qr/payload.txt', dove / 'testo.txt')
testo = testo_dal_png(dove / 'QR-di-prova.png', dove / 'testo.txt'); impronta = sha(testo.encode()); R = dict(caratteri=len(testo), sha256_testo=impronta, bit_usati=usati, bit_disponibili=MASSIMO, prove=[])
with sync_playwright() as p:
    for nome in ('edge', 'firefox'):
        for rifiuta in (False, True):
            b, pg, reg = apri(p, nome, RIFIUTA if rifiuta else ''); pg.goto(testo, wait_until='commit'); pg.wait_for_timeout(2500); pg.touchscreen.tap(400, 200); pg.wait_for_timeout(700)
            q = dict(browser=f'{nome} {b.version}', immagine='rifiutata apposta' if rifiuta else 'normale', **pg.evaluate("({partita: typeof O != 'undefined' && O.length > 0, musica: A.state, schermo_intero: !!document.fullscreenElement})"), scena_visibile=scena_visibile(pg))
            pg.keyboard.down('ArrowDown'); pg.wait_for_timeout(900); giu = pg.evaluate('y'); pg.keyboard.up('ArrowDown'); pg.touchscreen.tap(400, 200); pg.wait_for_timeout(200); q['caduta_e_ripartenza'] = giu == 301 and pg.evaluate('y') == 250; q['richieste_esterne'] = reg['richieste_esterne']; R['prove'].append(q); print(q); b.close()
buona = lambda q: q['partita'] and q['musica'] == 'running' and q['caduta_e_ripartenza']; print({k: v for k, v in R.items() if k != 'prove'})
sys.exit(salva('correzione', 'QR di prova con la correzione (NON e\' il gioco consegnato)', R, {'e\' lo stesso testo provato sul telefono': impronta.startswith(PROVATO), 'sta in un QR 40-L': usati <= MASSIMO, 'si gioca in Edge e Firefox': all(buona(q) and q['scena_visibile'] for q in R['prove'] if q['immagine'] == 'normale'), 'si gioca anche senza immagine': all(buona(q) for q in R['prove'] if q['immagine'] != 'normale')}))
