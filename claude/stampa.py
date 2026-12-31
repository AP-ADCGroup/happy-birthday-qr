"""Crea la pagina A4 da stampare (QR largo 170 mm) e verifica che il PDF, riletto a 200 dpi, contenga il payload esatto."""
import pathlib, sys
from playwright.sync_api import sync_playwright
Q = pathlib.Path(__file__).parent / 'qr'; svg = (Q / 'HappyBirthday-QR.svg').read_text('utf8'); svg = svg[svg.index('<svg'):]
html = f'''<!doctype html><html lang=it><meta charset=utf-8><title>Happy Birthday&lt;3</title><style>@page{{size:A4;margin:0}}body{{margin:10mm 20mm 0;font:11pt/1.38 Arial,sans-serif;color:#000}}h1{{font-size:20pt;margin:0 0 3mm;text-align:center}}
svg{{width:170mm;height:170mm;display:block}}.due{{display:grid;grid-template-columns:92mm 1fr;gap:8mm;margin-top:3mm}}h2{{font-size:13pt;margin:0 0 1mm;border-bottom:.4mm solid #000;padding-bottom:1mm}}ol{{margin:1.5mm 0 0;padding-left:5mm}}li{{margin-bottom:1mm}}p{{margin:2.5mm 0 0}}.nota{{font-size:9.5pt}}</style><h1>Happy Birthday&lt;3</h1>{svg}
<div class=due><div><h2>iPhone, con Comandi Rapidi</h2><ol><li>Solo la prima volta: apri l&rsquo;app <b>Comandi Rapidi</b>, tocca <b>+</b> e aggiungi in ordine le azioni <b>Scansiona un codice a barre o QR</b>, <b>URL</b> e <b>Apri URL</b>.<li>Nel campo di <b>URL</b> metti la variabile <b>Codice a barre/QR</b>.<li>Avvia il comando e inquadra tutto il codice: il gioco si apre in Safari.</ol>
<p class=nota>Puoi provare anche senza comando: con la Fotocamera tocca il simbolo piccolo in basso a destra e <b>Copia</b>; poi in Safari tieni premuta la barra degli indirizzi e scegli <b>Incolla e naviga</b>.</p></div>
<div><h2>Android, con Firefox o Edge</h2><ol><li>Inquadra tutto il codice con la <b>Fotocamera</b> e <b>copia</b> il testo che compare.<li>Apri <b>Firefox</b> o <b>Edge</b>, incolla il testo nella barra degli indirizzi e premi <b>Vai</b>.</ol>
<p class=nota>Chrome non va bene: al posto del gioco fa partire una ricerca.</p></div></div>
<p><b>Tocca lo schermo</b> per avviare la musica e gira il telefono in orizzontale. <b>Trascina il dito</b> per guidare la moto; se cadi, un tocco fa ripartire.</p>
<p class=nota>Il gioco &egrave; tutto in questo quadrato e funziona senza internet. Stampa al 100%, senza &ldquo;adatta alla pagina&rdquo;.</p>'''
with sync_playwright() as p:
    b = p.chromium.launch(channel='msedge', headless=True); pg = b.new_page(); pg.set_content(html); pg.pdf(path=Q / 'HappyBirthday-QR-A4.pdf', format='A4', print_background=True); b.close()
try:
    import pymupdf as fitz, numpy as np, zxingcpp
    d = fitz.open(Q / 'HappyBirthday-QR-A4.pdf'); px = d[0].get_pixmap(dpi=200); px.save(Q / 'anteprima-stampa.png'); a = np.frombuffer(px.samples, np.uint8).reshape(px.h, px.w, px.n)[..., :3]
    r = zxingcpp.read_barcodes(a.copy()); ok = bool(r) and r[0].text == (Q / 'payload.txt').read_text('utf8'); print('pagine', len(d), '| PDF riletto a 200 dpi:', 'IDENTICO' if ok else 'NON LETTO'); sys.exit(not ok)
except ImportError: print('PDF creato (verifica saltata: manca pymupdf)')
