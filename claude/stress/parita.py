"""6.000 passi con gli stessi comandi e gli stessi numeri casuali: il main.py del 2022, eseguito davvero, contro il testo letto dal QR.
Si confrontano i punti in cui ogni oggetto viene disegnato, non le variabili interne. Tempo simulato: un passo alla volta.
Uso: python stress/parita.py [seme]   -> stress/rapporti/parita.json"""
import base64, collections, io, os, random, sys, tempfile, types, zipfile
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
from comune import ORIGINALE, apri, inizia, salva, testo_dal_png

def estrai(dove):
    """Mette in una cartella temporanea i soli sette file del gioco (nello zip c'e' anche l'ambiente Python)."""
    with zipfile.ZipFile(ORIGINALE) as z:
        for i in z.infolist():
            if '/venv/' not in i.filename and '/.idea/' not in i.filename: z.extract(i, dove)
    return os.path.join(dove, 'HappyBirthday^3^')

def scala(s, misura):
    """pygame.transform.scale come la fa pygame 2.1.2, la versione chiesta da main.py: il pixel i viene da i * vecchia // nuova. Le versioni recenti ne scelgono altri."""
    import pygame
    (w, h), (W, H) = misura, s.get_size(); x, y = np.arange(w) * W // w, np.arange(h) * H // h; n = pygame.Surface((w, h), pygame.SRCALPHA, 32)
    pygame.surfarray.blit_array(n, pygame.surfarray.array3d(s)[x][:, y]); a = pygame.surfarray.pixels_alpha(n); a[:] = pygame.surfarray.array_alpha(s)[x][:, y]; del a; return n

def originale(comandi, dadi, foto=()):
    """Esegue main.py cosi' com'e'. Di pygame si sostituiscono tastiera, eventi, orologio e scala(); la tela annota ogni blit prima di disegnarlo."""
    os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy', PYGAME_HIDE_SUPPORT_PROMPT='1'); import pygame
    passi, tela, dado, cartella = [], [], iter(dadi), os.getcwd(); OGGETTI = {(1000, 350): 'sfondo', (80, 80): 'missile', (100, 52): 'moto', (50, 50): 'torta'}
    class Fine(Exception): pass
    class Tela:
        def __init__(s, vera): s.vera = vera
        def blit(s, cosa, dove): tela.append((OGGETTI.get(cosa.get_size(), 'strada'), *dove)); s.vera.blit(cosa, dove)
    def tasti():                                                               # letti una volta per passo: qui si chiude il passo prima
        if passi:
            passi[-1]['disegno'] = tela.copy()
            if len(passi) - 1 in foto: passi[-1]['foto'] = pygame.surfarray.array3d(pygame.display.get_surface()).swapaxes(0, 1)
        tela.clear()
        if len(passi) == len(comandi): raise Fine
        c = comandi[len(passi)]; passi.append(dict(caduta=False)); return collections.defaultdict(bool, {pygame.K_LEFT: c & 1, pygame.K_RIGHT: c & 2, pygame.K_UP: c & 4, pygame.K_DOWN: c & 8})
    def eventi():                                                              # dentro restart() il giocatore preme SPAZIO
        if sys._getframe(1).f_code.co_name != 'restart': return []
        passi[-1]['caduta'] = True; return [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)]
    vera, veri = pygame.display.set_mode, (pygame.key.get_pressed, pygame.event.get, pygame.time.Clock, random.randint, pygame.transform.scale)
    pygame.display.set_mode = lambda *a: Tela(vera(*a)); pygame.key.get_pressed, pygame.event.get, pygame.time.Clock = tasti, eventi, lambda: types.SimpleNamespace(tick=lambda f: 0)
    random.randint = lambda a, b: a + int(next(dado) * (b - a + 1)); pygame.transform.scale = scala
    sys.modules['pkg_resources'] = types.SimpleNamespace(working_set=[types.SimpleNamespace(key='pygame==2.1.2')])      # main.py crede di avere gia' tutto e non installa niente
    with tempfile.TemporaryDirectory() as t:
        os.chdir(estrai(t))
        try: exec(compile(open('main.py', encoding='utf8').read(), 'main.py', 'exec'), {'__name__': '__main__'})
        except Fine: pass
        finally: pygame.quit(); os.chdir(cartella); pygame.display.set_mode = vera; pygame.key.get_pressed, pygame.event.get, pygame.time.Clock, random.randint, pygame.transform.scale = veri
    return passi

# Nel gioco del QR i pezzi stanno in un'unica tavola: la riga di partenza dice quale oggetto e'. Il missile e' ritagliato di 23 righe vuote
PRIMA = '''window.requestAnimationFrame = () => 0;
  disegni = []; const vero = CanvasRenderingContext2D.prototype.drawImage;
  const MISURE = {0: [780, 300], 300: [900, 100], 400: [100, 52], 452: [80, 35], 487: [50, 50]};                       // ogni pezzo intero, senza ridurlo e senza trasparenza
  CanvasRenderingContext2D.prototype.drawImage = function (...a) { if (a.length == 9) { const m = MISURE[a[2]] || []; if (a[1] || a[3] != m[0] || a[4] != m[1] || a[7] != m[0] || a[8] != m[1] || this.globalAlpha < 1) throw Error('pezzo disegnato con misure diverse: ' + a.slice(1)) }
    if (a.length == 9) disegni.push([{0: 'sfondo', 300: 'strada', 400: 'moto', 452: 'missile', 487: 'torta'}[a[2]], a[5], a[6] - (a[2] == 452 ? 23 : 0)]); return vero.apply(this, a) };'''
GIOCA = '''([comandi, dadi, foto]) => { let d = 0, prima = 0; random = () => dadi[d++]; const T_ = (tipo, k) => dispatchEvent(new KeyboardEvent(tipo, {keyCode: k})), passi = [], TASTI = [37, 39, 38, 40];
  comandi.forEach((c, n) => { TASTI.forEach((k, i) => (c >> i & 1) != (prima >> i & 1) && T_(c >> i & 1 ? 'keydown' : 'keyup', k)); prima = c;
    disegni = []; F(T + 9.3); const caduta = !disegni.length; passi.push({caduta, disegno: disegni, foto: foto.includes(n) ? document.querySelector('canvas').toDataURL() : null}); if (caduta) T_('keydown', 32), T_('keyup', 32) });
  return passi }'''
def replica(comandi, dadi, foto=()):
    with sync_playwright() as p:
        b, pg, reg = apri(p, 'edge', PRIMA); pg.goto(testo_dal_png()); pg.wait_for_function("typeof O != 'undefined'", polling=50, timeout=20000); r = pg.evaluate(GIOCA, [comandi, dadi, list(foto)]); b.close(); assert not reg['errori'], reg
    for s in r: s['foto'] = s['foto'] and np.array(Image.open(io.BytesIO(base64.b64decode(s['foto'].split(',')[1]))).convert('RGB'))
    return r

if __name__ == '__main__':
    inizia('parita'); PASSI, SEME = 6000, int(sys.argv[1]) if len(sys.argv) > 1 else 2022; caso = random.Random(SEME)
    # comandi a tratti di 5-90 passi: ferma, diagonali, tasti opposti insieme, uscite dallo schermo, cadute. Bit: 1 sinistra, 2 destra, 4 su, 8 giu'
    COMANDI = []
    while len(COMANDI) < PASSI: COMANDI += [caso.choice([0, 0, 1, 2, 2, 3]) | caso.choice([0, 4, 4, 8, 8, 8, 12])] * caso.randint(5, 90)
    COMANDI = COMANDI[:PASSI]; DADI = [caso.random() for _ in range(2000)]
    A, B = originale(COMANDI, DADI), replica(COMANDI, DADI); assert len(A) == len(B) == PASSI
    cadute = [[i for i, s in enumerate(X) if s['caduta']] for X in (A, B)]; tipo = lambda s, k: [tuple(d[1:]) for d in s['disegno'] if d[0] == k]
    visibile = lambda m: -80 < m[0] < 780; uguali, ritardi = collections.Counter(), collections.Counter(); confrontati = altezze = coppie = sovrapposti = partita = 0; esempi = []
    for i, (a, b) in enumerate(zip(A, B)):
        if a['caduta'] or b['caduta']: partita += 1; continue                  # passo della caduta: l'originale mostra gia' la partita nuova, la replica resta ferma
        confrontati += 1
        for k in ('sfondo', 'strada', 'moto', 'torta'): uguali[k] += tipo(a, k) == tipo(b, k)
        ma, mb = tipo(a, 'missile'), tipo(b, 'missile'); pa, pb = [ma[j:j + 2] for j in range(0, len(ma), 2)], [mb[j:j + 2] for j in range(0, len(mb), 2)][::-1]      # coppie, dalla piu' vecchia
        uguali['missili'] += pa == pb; coppie += len(pa) == len(pb)
        for q, r in zip(pa, pb):
            for m, n in zip(q, r):
                if visibile(m) or visibile(n): ritardi[('prima partita' if not partita else 'dopo una ripartenza', n[0] - m[0])] += 1; altezze += m[1] != n[1]
        x, y = tipo(b, 'moto')[0]; sovrapposti += any(m[0] < x + 100 and m[0] + 80 > x and m[1] + 23 < y + 52 and m[1] + 58 > y for m in ma)
        if len(esempi) < 2 or (partita and len(esempi) < 4): esempi.append(dict(passo=i, partita=partita + 1, originale=dict(moto=tipo(a, 'moto')[0], strada=tipo(a, 'strada')[0], missile=pa[-1][0]), replica=dict(moto=tipo(b, 'moto')[0], strada=tipo(b, 'strada')[0], missile=pb[-1][0])))
    mx, my = zip(*[tipo(s, 'moto')[0] for s in B if not s['caduta']])
    R = dict(passi=PASSI, seme=SEME, passi_confrontati=confrontati, cadute=dict(originale=len(cadute[0]), replica=len(cadute[1]), stessi_passi=cadute[0] == cadute[1]), passi_con_posizione_identica={k: uguali[k] for k in ('sfondo', 'strada', 'moto', 'torta', 'missili')},
        missili=dict(altezze_diverse=altezze, spostamento_orizzontale={f'{k[0]}, {k[1]:+d} px': n for k, n in sorted(ritardi.items(), reverse=True)}, passi_con_lo_stesso_numero_di_coppie=coppie, significato='replica meno originale, missili visibili: +3 px = un passo di ritardo (9,3 ms), +6 px = due passi'),
        passi_con_moto_e_missile_sovrapposti=sovrapposti, campo_della_moto=dict(x=[min(mx), max(mx)], y=[min(my), max(my)]), passi_con_tasti_opposti=sum((c & 3) == 3 or (c & 12) == 12 for c in COMANDI), esempi=esempi)
    for k, v in R.items(): print(f'{k}: {v}')
    uguale = R['passi_con_posizione_identica']; sys.exit(salva('parita', '6.000 passi contro main.py del 2022, stessi comandi e stessi numeri casuali', R, {**{f'{k}: posizione identica in ogni passo': uguale[k] == confrontati for k in uguale}, 'cadute negli stessi passi': R['cadute']['stessi_passi']}))
