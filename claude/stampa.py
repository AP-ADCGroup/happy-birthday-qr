"""Crea la pagina A4 da stampare (QR largo 170 mm) e verifica che il PDF, riletto a 200 dpi, contenga il payload esatto."""
import pathlib, sys
from playwright.sync_api import sync_playwright
Q = pathlib.Path(__file__).parent / 'qr'; svg = (Q / 'HappyBirthday-QR.svg').read_text('utf8'); svg = svg[svg.index('<svg'):]
html = f'''<!doctype html><meta charset=utf-8><style>@page{{size:A4;margin:0}}body{{margin:14mm 20mm;font:12pt/1.45 Arial,sans-serif;color:#000}}h1{{font-size:20pt;margin:0 0 4mm;text-align:center}}
svg{{width:170mm;height:170mm;display:block}}ol{{margin:3mm 0 2mm;padding-left:7mm}}p{{margin:0;font-size:10pt}}</style><h1>Happy Birthday&lt;3</h1>{svg}
<ol><li>Apri la <b>Fotocamera</b> e inquadra il codice, tenendolo tutto dentro lo schermo.<li>Nel riquadro che compare tocca <b>Condividi</b> e scegli <b>Chrome</b>.<li>Tocca lo schermo: partono la musica e lo schermo intero. <b>Trascina il dito</b> per guidare la moto.</ol>
<p>Se manca &ldquo;Condividi&rdquo;: tocca <b>Copia</b>, apri il browser e incolla nella barra degli indirizzi. Non serve internet: tutto il gioco &egrave; in questo quadrato. Stampa al 100%, senza &ldquo;adatta alla pagina&rdquo;.</p>'''
with sync_playwright() as p:
    b = p.chromium.launch(channel='msedge', headless=True); pg = b.new_page(); pg.set_content(html); pg.pdf(path=Q / 'HappyBirthday-QR-A4.pdf', format='A4', print_background=True); b.close()
try:
    import pymupdf as fitz, numpy as np, zxingcpp
    d = fitz.open(Q / 'HappyBirthday-QR-A4.pdf'); px = d[0].get_pixmap(dpi=200); px.save(Q / 'anteprima-stampa.png'); a = np.frombuffer(px.samples, np.uint8).reshape(px.h, px.w, px.n)[..., :3]
    r = zxingcpp.read_barcodes(a.copy()); ok = bool(r) and r[0].text == (Q / 'payload.txt').read_text('utf8'); print('pagine', len(d), '| PDF riletto a 200 dpi:', 'IDENTICO' if ok else 'NON LETTO'); sys.exit(not ok)
except ImportError: print('PDF creato (verifica saltata: manca pymupdf)')
