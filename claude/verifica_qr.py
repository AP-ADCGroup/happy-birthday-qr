"""Rilegge il QR con decodificatori indipendenti dal generatore e confronta col payload, carattere per carattere.
Uso: python verifica_qr.py [immagine]"""
import sys, pathlib, hashlib
import numpy as np
from PIL import Image
Q = pathlib.Path(__file__).parent / 'qr'; img = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else Q / 'HappyBirthday-QR.png'
atteso = (Q / 'payload.txt').read_text('utf8'); im = Image.open(img).convert('L'); print(img.name, im.size, 'sha256 payload', hashlib.sha256(atteso.encode()).hexdigest()[:16])
def zxing():
    import zxingcpp; r = zxingcpp.read_barcodes(np.array(im)); return r[0].text if r else None
def zbar():
    from pyzbar.pyzbar import decode; r = decode(im); return r[0].data.decode('utf8') if r else None
def opencv():
    import cv2; return cv2.QRCodeDetector().detectAndDecode(np.array(im.resize((1480, 1480))))[0] or None
ok = 0
for f in (zxing, zbar, opencv):
    try: t = f()
    except Exception as e: t = None; print(f'  {f.__name__}: errore {str(e)[:90]}'); continue
    e = t == atteso; ok += e; print(f'  {f.__name__}:', 'IDENTICO' if e else 'non letto' if t is None else f'DIVERSO ({len(t)} caratteri)')
    if e and f is zxing: (Q / 'decodificato.txt').write_text(t, 'utf8')
sys.exit(ok == 0)
