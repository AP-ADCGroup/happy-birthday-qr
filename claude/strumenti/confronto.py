"""Rifa' le immagini di confronto: la scena del gioco letto dal QR, nello stesso istante di confronto/originale.png.
Uso: python strumenti/confronto.py   -> confronto/replica.png e confronto/affiancati.png   (richiede playwright e Microsoft Edge; prima vanno eseguiti build.mjs, genera_qr.py e verifica_qr.py)"""
import base64, io, pathlib
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

QUI = pathlib.Path(__file__).resolve().parent.parent; C = QUI / 'confronto'; testo = (QUI / 'qr/decodificato.txt').read_text('utf8'); originale = Image.open(C / 'originale.png').convert('RGB')
ISTANTE = [1, 250, -3, [500, 198]]                                             # moto x e y, strada, primo missile: come in originale.png
with sync_playwright() as p:
    b = p.chromium.launch(channel='msedge', headless=True); pg = b.new_page(); pg.goto(testo); pg.wait_for_function("typeof O != 'undefined' && O.length", timeout=20000)
    png = pg.evaluate('([a, b, d, m]) => { requestAnimationFrame = () => 0; x = a; y = b; z = d; O = [m]; F(T); return c.toDataURL() }', ISTANTE); b.close()
replica = Image.open(io.BytesIO(base64.b64decode(png.split(',')[1]))).convert('RGB')
nero = lambda im: (np.array(im)[:300] == 0).all(2); a, b = nero(originale), nero(replica)      # moto e missili sono neri: devono coincidere, tranne pochi pixel di bordo
diversi = int((a ^ b).sum()); print('pixel neri diversi:', diversi, 'su', int(a.sum())); assert diversi < 200, 'la scena non e\' nello stesso istante: controllare ISTANTE'      # la moto originale ha i bordi sfumati; spostarla di un pixel ne cambia centinaia
replica.save(C / 'replica.png', optimize=True); due = Image.new('RGB', (780, 800)); due.paste(originale, (0, 0)); due.paste(replica, (0, 400)); due.save(C / 'affiancati.png', optimize=True)
print('scritte', C / 'replica.png', 'e', C / 'affiancati.png')
