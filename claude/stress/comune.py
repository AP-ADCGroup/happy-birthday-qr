"""Parti comuni dello stress test: testo letto dal PNG, browser senza rete e con profilo vuoto, impronte del gioco, rapporti JSON."""
import base64, datetime, hashlib, io, json, os, pathlib, platform, re, sys
from importlib.metadata import PackageNotFoundError, version
import numpy as np, zxingcpp
from PIL import Image

sys.stdout.reconfigure(encoding='utf8')
QUI = pathlib.Path(__file__).resolve().parent; GIOCO = QUI.parent; RAPPORTI = QUI / 'rapporti'
PNG, PAYLOAD = GIOCO / 'qr/HappyBirthday-QR.png', GIOCO / 'qr/payload.txt'
ORIGINALE = GIOCO.parent / 'HappyBirthday^3^.zip'                  # il gioco del 2022, nella radice del repository
FILE = ['qr/HappyBirthday-QR.png', 'qr/HappyBirthday-QR.svg', 'qr/HappyBirthday-QR-A4.pdf', 'qr/payload.txt', 'src/gioco.js', 'src/avvio.js', 'src/sprite.json', 'src/sfondo.obu']
sha = lambda b: hashlib.sha256(b).hexdigest()

def testo_dal_png(png=PNG, atteso=PAYLOAD):
    """Il gioco come lo riceve chi inquadra il QR: solo il testo letto dall'immagine, uguale byte per byte a quello atteso."""
    r = zxingcpp.read_barcodes(np.array(Image.open(png).convert('L')))[0]
    assert r.bytes == atteso.read_bytes(), 'il PNG non contiene il testo atteso'
    return r.text

def apri(p, nome, prima='', browser=None, **contesto):
    """Avvia Edge, Firefox o WebKit da zero, con profilo vuoto e senza rete. 'prima' e' codice eseguito nella pagina prima del gioco. Con 'browser' usa quello, gia' aperto, con un profilo nuovo."""
    b = browser or (p.chromium.launch(channel='msedge', headless=True) if nome == 'edge' else getattr(p, nome).launch(headless=True))
    pg = b.new_context(**{**dict(viewport=dict(width=850, height=450), has_touch=True, offline=True), **contesto}).new_page()
    if prima: pg.add_init_script(prima)
    reg = dict(errori=[], richieste_esterne=[])
    pg.on('pageerror', lambda e: reg['errori'].append(str(e)[:200])); pg.on('websocket', lambda s: reg['richieste_esterne'].append(s.url[:200]))
    pg.on('request', lambda r: None if r.url.startswith(('data:', 'blob:', 'about:')) else reg['richieste_esterne'].append(r.url[:200]))
    return b, pg, reg

def scena_visibile(pg):
    """Guarda lo schermo, non le variabili: la citta' ha decine di migliaia di colori, una pagina vuota meno di cento."""
    return len(Image.open(io.BytesIO(pg.screenshot())).convert('RGB').getcolors(1 << 24)) > 1000

def iphone():
    """WebKit per Windows non ha le immagini AVIF e l'audio, che un iPhone ha: qui sono sostituiti. In piu' si tolgono le funzioni che su iPhone mancano."""
    f = io.BytesIO(); Image.open(GIOCO / 'sviluppo/sfondo.avif').save(f, 'PNG'); png = base64.b64encode(f.getvalue()).decode()
    return '''(() => { const f = createImageBitmap, png = Uint8Array.from(atob("%s"), c => c.charCodeAt()); createImageBitmap = () => f(new Blob([png])); window.conta ??= {};
  AudioContext = function () { this.state = 'suspended'; const t = performance.now(); Object.defineProperty(this, 'currentTime', {get: () => this.state == 'running' ? (performance.now() - t) / 1e3 : 0}); this.destination = {};
    this.createBuffer = (c, n) => { const d = new Float32Array(n); return {getChannelData: () => d} }; this.createBufferSource = () => ({buffer: 0, loop: 0, connect() {}, start() { conta.avvii++ }}); this.resume = async () => { this.state = 'running' } };
  for (const k of ['requestFullscreen', 'webkitRequestFullscreen', 'webkitRequestFullScreen']) delete Element.prototype[k] })();''' % png

def inizia(nome):
    """Toglie il rapporto vecchio: se la prova si ferma a meta', non deve restare il risultato di prima."""
    (RAPPORTI / f'{nome}.json').unlink(missing_ok=True)

def salva(nome, prova, risultati, controlli, **altro):
    """Scrive rapporti/NOME.json con l'esito di ogni controllo e le impronte del gioco provato. Restituisce 1 se un controllo non e' superato."""
    lib = {}
    for k in ('zxing-cpp', 'opencv-python-headless', 'numpy', 'scipy', 'pillow', 'playwright', 'pygame-ce', 'miniaudio', 'zopfli', 'segno'):
        try: lib[k] = version(k)
        except PackageNotFoundError: pass
    controlli = {k: bool(v) for k, v in controlli.items()}
    d = dict(prova=prova, superata=all(controlli.values()), controlli=controlli, data=datetime.date.today().isoformat(), sistema=f'{platform.system()} {platform.release()}, Python {platform.python_version()}', processore=f'{platform.processor()}, {os.cpu_count()} thread',
             librerie=lib, gioco_sha256={f: sha((GIOCO / f).read_bytes()) for f in FILE}, **altro, risultati=risultati)
    s = re.sub(r'\[[^\[\]{}]*\]', lambda m: re.sub(r'\s*\n\s*', ' ', m[0]).replace('[ ', '[').replace(' ]', ']'), json.dumps(d, indent=1, ensure_ascii=False))   # elenchi su una riga
    RAPPORTI.mkdir(exist_ok=True); (RAPPORTI / f'{nome}.json').write_text(s + '\n', 'utf8', newline='\n'); assert json.loads(s) == json.loads(json.dumps(d))
    print(); [print('SI' if v else 'NO', '', k) for k, v in controlli.items()]; return int(not d['superata'])
