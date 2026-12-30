"""Genera il QR definitivo (PNG, SVG, pagina di stampa) dai segmenti prodotti da build.mjs.
Uso: python genera_qr.py"""
import json, pathlib, segno
from segno import consts
Q = pathlib.Path(__file__).parent / 'qr'
seg = json.loads((Q / 'segmenti.json').read_text('utf8'))
MODI = {'byte': consts.MODE_BYTE, 'numeric': consts.MODE_NUMERIC}
qr = segno.make([(d, MODI[m], None) for m, d in seg], error='l', boost_error=False, micro=False, mask=2)   # maschera 2: la piu' leggibile (strumenti/simula-scansione.py)
n = qr.symbol_size(scale=1, border=0)[0]
assert ''.join(d for _, d in seg) == (Q / 'payload.txt').read_text('utf8')
qr.save(Q / 'HappyBirthday-QR.png', scale=20, border=4)                       # 3700x3700 pixel
qr.save(Q / 'HappyBirthday-QR.svg', scale=1, border=4, unit='mm', omitsize=False, xmldecl=True, svgclass=None, lineclass=None, title='Happy Birthday<3')
info = dict(versione=qr.version, correzione=qr.error, maschera=qr.mask, moduli=n, modi=[m for m, _ in seg], caratteri=sum(len(d) for _, d in seg))
(Q / 'qr.json').write_text(json.dumps(info, indent=1), 'utf8'); print(info)
