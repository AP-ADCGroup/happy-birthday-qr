"""Crea la pagina A4 da stampare (QR largo 170 mm) e verifica che il PDF, riletto a 200 dpi, contenga il payload esatto."""
import pathlib, sys
from playwright.sync_api import sync_playwright
Q = pathlib.Path(__file__).parent / 'qr'; svg = (Q / 'HappyBirthday-QR.svg').read_text('utf8'); svg = svg[svg.index('<svg'):]
html = f'''<!doctype html><meta charset=utf-8><title>Happy Birthday&lt;3</title><style>@page{{size:A4;margin:0}}body{{margin:14mm 20mm;font:12pt/1.45 Arial,sans-serif;color:#000}}h1{{font-size:20pt;margin:0 0 4mm;text-align:center}}
svg{{width:170mm;height:170mm;display:block}}ol{{margin:3mm 0 2mm;padding-left:7mm}}p{{margin:0;font-size:10pt}}</style><h1>Happy Birthday&lt;3</h1>{svg}
<ol><li>Inquadra il codice con la <b>Fotocamera</b> o con un'app per i QR, tenendolo tutto dentro lo schermo, e <b>copia</b> il testo che compare.<li>Apri <b>Firefox</b> o <b>Edge</b>, incolla il testo nella barra degli indirizzi e premi <b>Vai</b>.<li>Tocca lo schermo per avviare la musica. <b>Trascina il dito</b> per guidare la moto; se cadi, un tocco fa ripartire.</ol>
<p>Per telefoni Android: su iPhone non &egrave; ancora stato provato. Chrome non va bene, perch&eacute; al posto del gioco fa partire una ricerca. Non serve internet: tutto il gioco &egrave; in questo quadrato. Stampa al 100%, senza &ldquo;adatta alla pagina&rdquo;.</p>'''
with sync_playwright() as p:
    b = p.chromium.launch(channel='msedge', headless=True); pg = b.new_page(); pg.set_content(html); pg.pdf(path=Q / 'HappyBirthday-QR-A4.pdf', format='A4', print_background=True); b.close()
try:
    import pymupdf as fitz, numpy as np, zxingcpp
    d = fitz.open(Q / 'HappyBirthday-QR-A4.pdf'); px = d[0].get_pixmap(dpi=200); px.save(Q / 'anteprima-stampa.png'); a = np.frombuffer(px.samples, np.uint8).reshape(px.h, px.w, px.n)[..., :3]
    r = zxingcpp.read_barcodes(a.copy()); ok = bool(r) and r[0].text == (Q / 'payload.txt').read_text('utf8'); print('pagine', len(d), '| PDF riletto a 200 dpi:', 'IDENTICO' if ok else 'NON LETTO'); sys.exit(not ok)
except ImportError: print('PDF creato (verifica saltata: manca pymupdf)')
