"""Avvio senza rete, comandi e 100 cadute con ripartenza, alternando SPAZIO e tocco.
Si prova il testo letto dal PNG, in tempo reale, con tasti e tocchi inviati dal browser.
Uso: python stress/gioco.py edge|firefox|webkit [--diagnosi]   -> stress/rapporti/gioco-BROWSER.json
--diagnosi NON prova il gioco consegnato e non conta nel confronto: la pagina di prova sostituisce il pezzo che blocca
quel browser, per sapere se il resto funziona. Il risultato va in un rapporto separato (gioco-BROWSER-diagnosi.json)."""
import base64, io, sys, time
from PIL import Image
from playwright.sync_api import sync_playwright
from comune import GIOCO, QUI, apri, inizia, salva, scena_visibile, testo_dal_png

nome, diagnosi = sys.argv[1], '--diagnosi' in sys.argv; CICLI, AVVII, ATTESA = 100, 5, 5; rapporto = f'gioco-{nome}{"-diagnosi" * diagnosi}'; inizia(rapporto)
# Conta senza cambiare il gioco: primo fotogramma, contesti audio, avvii della musica, giri del gioco per fotogramma. 'orecchio' ascolta cio' che va agli altoparlanti
OSSERVA = '''(() => { const C = window.AudioContext, P = window.AudioBufferSourceNode?.prototype, s = P?.start, N = window.AudioNode?.prototype, k = N?.connect, r = requestAnimationFrame;
  window.conta = {contesti: 0, avvii: 0, giri: 0, fotogrammi: 0, ultimo: -1, primo: null}; window.orecchio = null;
  if (C) AudioContext = function (...a) { conta.contesti++; return new C(...a) };
  if (P) P.start = function (...a) { conta.avvii++; return s.apply(this, a) };
  if (N) N.connect = function (d, ...a) { if (d === this.context.destination) k.call(this, orecchio = this.context.createAnalyser()); return k.call(this, d, ...a) };
  requestAnimationFrame = f => r(t => { if (f === window.F) { conta.primo ??= performance.now(); conta.giri++; if (t != conta.ultimo) conta.fotogrammi++, conta.ultimo = t } f(t) }) })();'''
# Firefox: la scatola 'mdat' (8 byte) attorno ai dati AV1
MDAT = '''(() => { const f = createImageBitmap; createImageBitmap = async b => { const u = new Uint8Array(await b.arrayBuffer()), v = new DataView(u.buffer); let i = 0;
  while (v.getUint32(i) != 272 || v.getUint32(i + 4) != 772) i++;                      // iloc: i dati AV1 iniziano al byte 272 e sono 772
  v.setUint32(i, 280); return f(new Blob([u.slice(0, 272), Uint8Array.of(0, 0, 3, 12, 109, 100, 97, 116), u.slice(272, 1044)])) } })();'''
# WebKit per Windows non ha OffscreenCanvas, AVIF e audio, che un iPhone ha: qui sono sostituiti. In piu' si tolgono le funzioni che su iPhone mancano
def iphone():
    f = io.BytesIO(); Image.open(GIOCO / 'sviluppo/sfondo.avif').save(f, 'PNG'); png = base64.b64encode(f.getvalue()).decode()
    return '''(() => { const f = createImageBitmap, png = Uint8Array.from(atob("%s"), c => c.charCodeAt()); createImageBitmap = () => f(new Blob([png]));
  OffscreenCanvas = function (w, h) { return Object.assign(document.createElement('canvas'), {width: w, height: h}) };
  AudioContext = function () { this.state = 'suspended'; const t = performance.now(); Object.defineProperty(this, 'currentTime', {get: () => this.state == 'running' ? (performance.now() - t) / 1e3 : 0}); this.destination = {};
    this.createBuffer = (c, n) => { const d = new Float32Array(n); return {getChannelData: () => d} }; this.createBufferSource = () => ({buffer: 0, loop: 0, connect() {}, start() { conta.avvii++ }}); this.resume = async () => { this.state = 'running' } };
  for (const k of ['requestFullscreen', 'webkitRequestFullscreen', 'webkitRequestFullScreen']) delete Element.prototype[k] })();''' % png
STATO = '''new Promise(k => setTimeout(() => { const p = w.getImageData(0, 0, 780, 400).data; let h = 0; for (let i = 0; i < p.length; i += 4) h = Math.imul(h ^ p[i] ^ p[i + 1] << 8 ^ p[i + 2] << 16, 16777619);
  const b = new Float32Array(2048); if (orecchio) orecchio.getFloatTimeDomainData(b);
  k({x, y, z, T, coppie: O.length, missile: O[0] && O[0][0], pixel: h, audio: A.state, volume: Math.sqrt(b.reduce((s, v) => s + v * v, 0) / 2048), orologio: A.currentTime, ora: performance.now()}) }, MS))'''
DITO = '''async ([tipo, x, y]) => dispatchEvent(new PointerEvent(tipo, {clientX: x, clientY: y, buttons: +(tipo != 'pointerup'), pointerType: 'touch', bubbles: true}))'''
testo = testo_dal_png(); R = dict(browser=nome, gioco_consegnato=not diagnosi)

def dito_vero(p):
    """Tocchi inviati attraverso Edge su uno schermo da telefono in verticale, senza schermo intero: e' la condizione di un iPhone, o di Android prima del primo tocco."""
    b, pg, _ = apri(p, 'edge', 'delete Element.prototype.requestFullscreen;', viewport=dict(width=412, height=892), device_scale_factor=2.6, is_mobile=True); cdp = pg.context.new_cdp_session(pg); pg.goto(testo); pg.wait_for_function("typeof O != 'undefined' && O.length", polling=50, timeout=15000)
    tocca = lambda tipo, *q: cdp.send('Input.dispatchTouchEvent', dict(type=tipo, touchPoints=[dict(x=x, y=y) for x, y in q])); fondo = pg.evaluate('c.getBoundingClientRect().bottom'); r = {}      # coordinate della pagina, larga 980 punti
    for dove, y in (('sul_gioco', fondo / 2), ('sotto_il_gioco', fondo + 150)):
        x0 = pg.evaluate('x'); tocca('touchStart', (150, y)); [(tocca('touchMove', (150 + d, y)), pg.wait_for_timeout(16)) for d in range(8, 81, 8)]; pg.wait_for_timeout(300); tocca('touchEnd'); pg.wait_for_timeout(60); x1 = pg.evaluate('x'); pg.wait_for_timeout(400); x2 = pg.evaluate('x')
        r[dove] = dict(guida_la_moto=x1 > x0, si_ferma_quando_alzo_il_dito=x2 == x1, pixel_percorsi_dopo=x2 - x1); pg.evaluate('K = []')
    b.close(); return r

with sync_playwright() as p:
    # ---- avvio: browser nuovo e profilo vuoto ogni volta. Riuscito = il gioco gira E la scena si vede sullo schermo
    tempi, visibili, errori, rete = [], [], [], []; aggiunte = {'firefox': MDAT, 'webkit': iphone()}.get(nome, '') if diagnosi else ''
    schermo = {k: v for k, v in p.devices['iPhone 17'].items() if k != 'default_browser_type'} if nome == 'webkit' else {}
    for k in range(AVVII):
        b, pg, reg = apri(p, nome, aggiunte + OSSERVA, **schermo); limite = time.time() + ATTESA; primo = None
        pg.goto(testo, wait_until='commit')
        while primo is None and time.time() < limite: pg.wait_for_timeout(40); primo = pg.evaluate('conta.primo')
        if primo: pg.wait_for_timeout(300)
        tempi.append(primo and round(primo)); visibili.append(scena_visibile(pg)); errori += reg['errori']; rete += reg['richieste_esterne']
        if k < AVVII - 1: b.close()
    if not diagnosi: (QUI / 'immagini').mkdir(exist_ok=True); pg.screenshot(path=QUI / f'immagini/avvio-{nome}.jpg', type='jpeg', quality=80, scale='css')
    riusciti = sum(t is not None and v for t, v in zip(tempi, visibili))
    R |= dict(versione=b.version, avvio=dict(prove=AVVII, riusciti=riusciti, scena_visibile=sum(visibili), attesa_massima_s=ATTESA, ms_al_primo_fotogramma=tempi, richieste_esterne=rete, errori=sorted(set(errori)), titolo=pg.title()))
    print(nome, b.version, '| avvii riusciti', riusciti, 'su', AVVII, '| ms', tempi, '| errori', R['avvio']['errori'], '| rete', rete); K = {f'parte in {AVVII} avvii su {AVVII} e la scena si vede': riusciti == AVVII, 'nessuna richiesta esterna': not rete}

    if primo is None:
        pg.touchscreen.tap(pg.viewport_size['width'] // 2, 100); pg.wait_for_timeout(900)      # che cosa succede a chi tocca lo schermo lo stesso?
        R['dopo_un_tocco'] = dict(**pg.evaluate("({musica: typeof A == 'undefined' ? 'assente' : A.state, schermo_intero: !!document.fullscreenElement})"), scena_visibile=scena_visibile(pg))
        R['comandi'] = R['ripartenze'] = 'non eseguibile: il gioco non parte'; K['100 ripartenze su 100'] = False; print('ripartenze: 0 su', CICLI, '(il gioco non parte) | dopo un tocco', R['dopo_un_tocco'])
    else:
        stato = lambda ms=0: pg.evaluate(STATO.replace('MS', str(ms))); aspetta = lambda c, ms=4000: pg.evaluate(f'new Promise(k => {{ const t = performance.now(), i = setInterval(() => {{ const si = !!({c}); if (si || performance.now() - t > {ms}) clearInterval(i), k(si) }}, 2) }})')
        # ---- comandi e regole
        a = stato(); pg.keyboard.down('ArrowRight'); pg.keyboard.down('ArrowUp'); s0 = stato(100); s1 = stato(600); pg.keyboard.up('ArrowRight'); pg.keyboard.up('ArrowUp'); s2 = stato(50); s3 = stato(150); v = lambda q: round(abs(s1[q] - s0[q]) / (s1['ora'] - s0['ora']) * 1000, 1)
        C = dict(diagonale=dict(esito=s1['x'] > a['x'] and s1['y'] < a['y'], px_al_secondo=[v('x'), v('y')]), rilascio_ferma_la_moto=(s2['x'], s2['y']) == (s3['x'], s3['y']))
        pg.evaluate(DITO, ['pointerdown', 200, 200]); pg.evaluate(DITO, ['pointermove', 240, 200]); s0 = stato(30); s1 = stato(300); pg.evaluate(DITO, ['pointerup', 240, 200]); s2 = stato(50); s3 = stato(100)
        C['trascinare_il_dito_guida'] = dict(esito=s1['x'] > s0['x'] and s1['y'] == s0['y'] and s2['x'] == s3['x'], nota='eventi generati dalla pagina: non provano come il browser gestisce un dito vero')
        # la moto si mette all'altezza del prossimo missile e aspetta che la attraversi
        aspetta('O[0][0] > 560'); alto = pg.evaluate('O[0][1] - 9'); tasto = 'ArrowUp' if s3['y'] > alto else 'ArrowDown'; pg.keyboard.down(tasto); aspetta(f'y {"<=" if tasto == "ArrowUp" else ">="} {alto}'); pg.keyboard.up(tasto); q = stato()
        n = pg.evaluate('''new Promise(k => { const o = O[0], t = performance.now(); let n = 0, u = -1; const i = setInterval(() => { if (performance.now() - t > 6000) return clearInterval(i), k(-1); if (T == u) return; u = T; o[0] < x + 100 && o[0] + 80 > x && y < o[1] + 35 && y + 52 > o[1] && n++; if (o[0] + 80 < x) clearInterval(i), k(n) }, 4) })'''); s = stato()
        C['missile_attraversa_la_moto'] = dict(esito=n > 0 and (s['x'], s['y']) == (q['x'], q['y']) and s['T'] > q['T'], fotogrammi_sovrapposti=n)
        R['comandi'] = C; print('comandi', C)
        # ---- 100 cadute vere: freccia giu' fino a finire sotto la strada, poi SPAZIO oppure un tocco
        cicli, volumi, inizio = [], [], stato(); giri = pg.evaluate('({...conta})'); durata = time.time(); largo = pg.viewport_size['width']
        for n in range(1, CICLI + 1):
            modo = 'spazio' if n % 2 else 'tocco'; pg.keyboard.down('ArrowDown'); caduta = aspetta('y > 300', 2500); a, b1 = stato(10), stato(34); pg.keyboard.up('ArrowDown')
            ferma = caduta and a['y'] == 301 and all(a[q] == b1[q] for q in ('x', 'y', 'z', 'missile', 'pixel'))
            pg.keyboard.press('Space') if modo == 'spazio' else pg.touchscreen.tap(largo // 2, 100)
            c, d = stato(20), stato(30); volumi.append(d['volume']); nuova = (c['x'], c['y'], c['coppie']) == (1, 250, 1) and c['missile'] > b1['missile'] and -c['z'] / 3 <= (c['ora'] - b1['ora']) / 9.3 + 2      # missili nuovi e strada ripartita dall'inizio
            cicli.append([n, modo, ferma, nuova and d['T'] > c['T'] and d['missile'] < c['missile'] and c['pixel'] != b1['pixel'] != d['pixel'] and d['audio'] == 'running'])
            if not caduta: break                                               # gioco bloccato: inutile insistere
        fine = stato(); ora = pg.evaluate('({...conta})'); durata = time.time() - durata; visibile = scena_visibile(pg)
        pg.keyboard.down('ArrowRight'); s0 = stato(100); s1 = stato(800); pg.keyboard.up('ArrowRight'); buoni = [c for c in cicli if c[2] and c[3]]; finto = nome == 'webkit'
        R['ripartenze'] = dict(cicli=CICLI, riuscite=len(buoni), con_spazio=sum(c[1] == 'spazio' for c in buoni), con_tocco=sum(c[1] == 'tocco' for c in buoni), primo_ciclo_fallito=next((c[0] for c in cicli if c not in buoni), None), durata_s=round(durata, 1), scena_visibile_alla_fine=visibile,
            audio=dict(simulato=finto, contesti=ora['contesti'], avvii_del_ciclo=ora['avvii'], stato=fine['audio'], cicli_in_cui_si_sente=None if finto else sum(q > .005 for q in volumi), volume_massimo=None if finto else round(max(volumi), 3), orologio_audio_s=round(fine['orologio'] - inizio['orologio'], 1), secondi_trascorsi=round((fine['ora'] - inizio['ora']) / 1000, 1)),
            giri_del_gioco_per_fotogramma=round((ora['giri'] - giri['giri']) / (ora['fotogrammi'] - giri['fotogrammi']), 3), px_al_secondo_dopo=v('x'), errori=sorted(set(reg['errori'])), richieste_esterne=reg['richieste_esterne'],
            legenda_cicli='[numero, ripartenza, immagine ferma dopo la caduta, partita nuova in movimento]', elenco=cicli); r = R['ripartenze']
        print('ripartenze', {k: v for k, v in r.items() if k not in ('elenco', 'legenda_cicli')})
        K |= {'diagonale, rilascio e missile che attraversa la moto': C['diagonale']['esito'] and C['rilascio_ferma_la_moto'] and C['missile_attraversa_la_moto']['esito'], 'il dito guida la moto': C['trascinare_il_dito_guida']['esito'], f'{CICLI} ripartenze su {CICLI}': len(buoni) == CICLI, 'la scena si vede ancora alla fine': visibile,
              'la musica parte una volta sola': ora['avvii'] == 1, 'un solo giro del gioco per fotogramma': r['giri_del_gioco_per_fotogramma'] == 1, 'velocita\' invariata dopo le ripartenze (107,5 px/s, entro il 3%)': abs(r['px_al_secondo_dopo'] / 107.5 - 1) < .03, 'nessuna richiesta esterna': not rete + reg['richieste_esterne']}
        if not finto: K['la musica si sente'] = r['audio']['cicli_in_cui_si_sente'] > CICLI / 2      # gli ultimi secondi del brano sono silenziosi anche nell'originale
        if schermo:                                                            # quanto si vede del gioco sullo schermo di un iPhone, che non ha lo schermo intero
            R['schermo_iphone'] = {}
            for verso, d in (('verticale', 'iPhone 17'), ('orizzontale', 'iPhone 17 landscape')):
                pg.set_viewport_size(p.devices[d]['viewport']); pg.wait_for_timeout(400); R['schermo_iphone'][verso] = dict(punti=list(p.devices[d]['viewport'].values()), **pg.evaluate('''() => { const r = c.getBoundingClientRect(), v = Math.min(innerHeight, r.bottom) - Math.max(0, r.top);
                  return {pagina: [innerWidth, innerHeight], gioco: [Math.round(r.width), Math.round(r.height)], altezza_visibile: +(v / r.height).toFixed(2), righe_visibili_su_400: Math.round(v / r.height * 400)} }''')); (QUI / 'immagini').mkdir(exist_ok=True); pg.screenshot(path=QUI / f'immagini/iphone-{verso}.jpg', type='jpeg', quality=80, scale='css')
            print('schermo iPhone', R['schermo_iphone']); K['sullo schermo di un iPhone si vede tutto il gioco'] = all(q['righe_visibili_su_400'] == 400 for q in R['schermo_iphone'].values())
    b.close()
    if nome == 'edge':
        R['dito_vero_senza_schermo_intero'] = q = dito_vero(p); print('dito vero', q); K['dito vero: guida e si ferma, sul gioco'] = q['sul_gioco']['guida_la_moto'] and q['sul_gioco']['si_ferma_quando_alzo_il_dito']; K['dito vero: si ferma anche sotto il gioco'] = q['sotto_il_gioco']['si_ferma_quando_alzo_il_dito']
sys.exit(salva(rapporto, 'avvio senza rete, comandi, 100 cadute e ripartenze' + ' (DIAGNOSI: non e\' il gioco consegnato)' * diagnosi, R, K))
