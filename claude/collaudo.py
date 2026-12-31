"""Collauda il gioco usando SOLO il testo riletto dal QR (qr/decodificato.txt), senza rete, in Edge con lo schermo di un telefono (412x892 punti).
Uso: python collaudo.py   (richiede playwright e Microsoft Edge)"""
import json, pathlib, sys, time
from playwright.sync_api import sync_playwright
Q = pathlib.Path(__file__).parent / 'qr'; url = (Q / 'decodificato.txt').read_text('utf8'); esiti = []
def prova(nome, ok, nota=''): esiti.append(dict(prova=nome, esito=bool(ok), nota=str(nota))); print('OK  ' if ok else 'NO  ', nome, nota)
with sync_playwright() as p:
    b = p.chromium.launch(channel='msedge', headless=True)
    # ---- telefono: tocco, schermo 412x892 punti
    ctx = b.new_context(viewport=dict(width=412, height=892), device_scale_factor=2.625, is_mobile=True, has_touch=True, offline=True)
    pg = ctx.new_page(); rete, err = [], []
    pg.on('request', lambda r: rete.append(r.url[:60]) if not r.url.startswith(('data:', 'blob:')) else None); pg.on('pageerror', lambda e: err.append(str(e)[:120]))
    t = time.time(); pg.goto(url); pg.wait_for_function('typeof O!="undefined"&&O.length', timeout=20000); prova('avvio offline', True, f'{time.time()-t:.2f} s')
    prova('titolo originale', pg.title() == 'Happy Birthday<3', pg.title()); st = lambda: pg.evaluate('({x,y,z,n:O.length,O:O.map(o=>[...o]),T})')
    s = st(); prova('partenza moto (1,250)', (s['x'], s['y']) == (1, 250)); prova('audio in attesa del primo tocco', pg.evaluate('A.state') == 'suspended')
    cdp = ctx.new_cdp_session(pg); tocco = lambda t, *p: cdp.send('Input.dispatchTouchEvent', dict(type=t, touchPoints=[dict(x=x, y=y) for x, y in p]))
    tocco('touchStart', (200, 300)); tocco('touchMove', (240, 300)); a = st(); pg.wait_for_timeout(1000); c = st(); tocco('touchEnd'); via = time.time(); pg.wait_for_timeout(400)
    while pg.evaluate('A.state') != 'running' and time.time() - via < 3: pg.wait_for_timeout(50)      # il primo audio di un browser appena aperto puo' tardare qualche decimo
    audio = (pg.evaluate('A.state') == 'running', f'entro {time.time() - via:.1f} s')
    dt = (c['T'] - a['T']) / 1000; v = (c['x'] - a['x']) / dt; prova('trascina a destra = freccia destra', c['x'] > a['x'] and c['y'] == a['y'], f'{v:.0f} px/s (originale misurato 107)')
    prova('audio parte col tocco', *audio); prova('schermo intero al primo tocco', pg.evaluate('document.fullscreenElement===c'))
    f = st(); pg.wait_for_timeout(150); prova('dito alzato = moto ferma', st()['x'] == f['x'])
    # missili: attraversano la moto senza collisione (come nell'originale) e si rinnovano
    pg.evaluate('O=[[300,173]];x=300;y=200'); pg.wait_for_timeout(700); s = st(); prova('missile attraversa la moto senza effetto', s['x'] == 300 and s['y'] == 200 and s['n'] == 2, f"coppie {s['n']}, nuova a x={s['O'][0][0]:.0f}")
    a = st(); pg.wait_for_timeout(500); c = st(); vm = (a['O'][0][0] - c['O'][0][0]) / ((c['T'] - a['T']) / 1000); prova('velocita missili', abs(vm - 322) < 8, f'{vm:.0f} px/s (originale 3 px x 107 = 322)')
    camp = pg.evaluate('''()=>{let X=[],Y=[];for(let i=0;i<4000;i++){O=[];T-=9.3;F(T+9.2);X.push(O[0][0]);Y.push(O[0][1]-23)}return [Math.min(...X),Math.max(...X),Math.min(...Y),Math.max(...Y)]}''')
    prova('posizioni casuali 800-950 / 150-200', camp == [797, 947, 150, 200], camp)      # come in main.py, il missile si sposta di 3 prima di essere disegnato
    zs = pg.evaluate('''()=>{let S=new Set;for(let i=0;i<200;i++){T-=9.3;F(T+9.2);S.add(z)}return [Math.min(...S),Math.max(...S),S.size]}'''); prova('strada: ciclo 0..-120 a passi di 3', zs == [-120, 0, 41], zs)
    # caduta: oltre y=300 l'immagine si ferma finche' non si tocca
    pg.evaluate('I();x=50;y=290'); tocco('touchStart', (200, 300)); tocco('touchMove', (200, 360)); pg.wait_for_timeout(500); s = st(); pg.wait_for_timeout(200); s2 = st(); tocco('touchEnd')
    prova('caduta sotto la strada = fermo immagine', s['y'] == 301 and s2['z'] == s['z'], f"y={s['y']}"); pg.wait_for_timeout(200)
    tocco('touchStart', (200, 300)); tocco('touchEnd'); pg.wait_for_timeout(120); s = st(); prova('un tocco fa ripartire da capo', (s['x'], s['y']) == (1, 250))
    prova('nessuna richiesta di rete', not rete, rete); prova('nessun errore', not [e for e in err if 'lock' not in e.lower()], err[:2]); ctx.close()
    # ---- computer: tastiera
    pg = b.new_page(viewport=dict(width=900, height=600)); pg.goto(url); pg.wait_for_function('typeof O!="undefined"&&O.length', timeout=20000); st = lambda: pg.evaluate('({x,y,z})')
    pg.keyboard.down('ArrowRight'); pg.keyboard.down('ArrowUp'); pg.wait_for_timeout(500); pg.keyboard.up('ArrowRight'); pg.keyboard.up('ArrowUp'); s = st(); prova('tastiera: diagonale destra+su', s['x'] > 20 and s['y'] < 230, s)
    pg.evaluate('y=300'); pg.keyboard.press('ArrowDown', delay=60); pg.wait_for_timeout(80); a = st(); pg.keyboard.press('Space'); pg.wait_for_timeout(60); s = st(); prova('tastiera: SPAZIO riparte dopo la caduta', a['y'] == 301 and (s['x'], s['y']) == (1, 250), (a['y'], s['y']))
    b.close()
(Q / 'collaudo.json').write_text(json.dumps(esiti, indent=1, ensure_ascii=False), 'utf8'); n = sum(e['esito'] for e in esiti); print(f'\n{n}/{len(esiti)} prove superate'); sys.exit(n != len(esiti))
