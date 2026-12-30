"""Simula la fotografia del QR stampato (prospettiva, rotazione, sfocatura, rumore, ombra, JPEG) e misura quante volte si legge,
per ciascuna delle 8 maschere possibili. Uso: python simula-scansione.py [maschera]  -> scrive qr/scansioni.json"""
import sys, json, pathlib, io, numpy as np, cv2, segno, zxingcpp
from concurrent.futures import ProcessPoolExecutor
from segno import consts
Q = pathlib.Path(__file__).parent.parent / 'qr'; seg = json.loads((Q / 'segmenti.json').read_text('utf8')); atteso = ''.join(d for _, d in seg)
def simbolo(m):
    q = segno.make([(d, {'byte': consts.MODE_BYTE, 'numeric': consts.MODE_NUMERIC}[k], None) for k, d in seg], error='l', boost_error=False, micro=False, mask=m)
    return np.pad(np.array([[255 * (1 - v) for v in r] for r in q.matrix], np.uint8), 4, constant_values=255)
def foto(M, ppm, rng):
    """ppm = pixel della fotocamera per modulo"""
    n = M.shape[0]; A = cv2.resize(M, None, fx=8, fy=8, interpolation=cv2.INTER_NEAREST).astype(np.float32); L = n * 8; w = n * ppm; W = int(w * 1.35); t = rng.uniform(-.06, .06, (4, 2)) * w
    a = rng.uniform(-8, 8) * np.pi / 180; R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]); P = (np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]]) * w / 2) @ R.T + W / 2 + t
    A = cv2.GaussianBlur(A, (0, 0), 8 / ppm * .5); H = cv2.getPerspectiveTransform(np.float32([[0, 0], [L, 0], [L, L], [0, L]]), np.float32(P)); I = cv2.warpPerspective(A, H, (W, W), flags=cv2.INTER_LINEAR, borderValue=205)
    I = cv2.GaussianBlur(I, (0, 0), rng.uniform(.5, .9)); y, x = np.mgrid[0:W, 0:W] / W; I = 25 + I * .8 * (1 - .35 * (x * rng.uniform(-1, 1) + y * rng.uniform(-1, 1))); I += rng.normal(0, 5, I.shape)
    return cv2.imdecode(cv2.imencode('.jpg', np.clip(I, 0, 255).astype(np.uint8), [1, 85])[1], 0)
def legge(I):
    from pyzbar.pyzbar import decode, ZBarSymbol
    r = zxingcpp.read_barcodes(I, formats=zxingcpp.BarcodeFormat.QRCode); a = bool(r) and r[0].text == atteso
    z = decode(I, symbols=[ZBarSymbol.QRCODE]); b = bool(z) and z[0].data.decode('utf8', 'replace') == atteso; return a, b
def lavoro(a):
    m, ppm, s = a; return m, ppm, *legge(foto(simbolo(m), ppm, np.random.default_rng(s)))
if __name__ == '__main__':
    MM = [int(sys.argv[1])] if len(sys.argv) > 1 else range(8); PP = (3, 4, 5, 6); N = 12 if len(sys.argv) > 1 else 5
    with ProcessPoolExecutor(8) as ex: R = list(ex.map(lavoro, [(m, p, 100 * p + k) for m in MM for p in PP for k in range(N)], chunksize=4))
    out = {}
    for m in MM:
        riga = {f'{p} px/modulo': [sum(r[i] for r in R if r[0] == m and r[1] == p) for i in (2, 3)] + [N] for p in PP}; out[m] = riga
        print('maschera', m, ' '.join(f'{k}: ZXing {v[0]}/{N} ZBar {v[1]}/{N} |' for k, v in riga.items()))
    (Q / 'scansioni.json').write_text(json.dumps(out, indent=1), 'utf8')
