"""Avvio, fluidita', velocita' e memoria in Edge, anche con il processore rallentato come su un telefono piu' lento, e velocita' vera dell'originale.
Uso: python stress/prestazioni.py   -> stress/rapporti/prestazioni.json      (solo con 'uv' installato misura l'originale anche con pygame 2.1.2: la prima volta scarica circa 30 MB)"""
import json, shutil, statistics, subprocess, sys, tempfile
from playwright.sync_api import sync_playwright
from comune import QUI, apri, inizia, salva, testo_dal_png
from parita import estrai
PRIMO = "(() => { const r = requestAnimationFrame; primo = null; requestAnimationFrame = f => r(t => { if (f === window.F) primo ??= performance.now(); f(t) }) })();"
inizia('prestazioni')
# durata del lavoro di ogni fotogramma e intervallo fra i fotogrammi, per 3 secondi. I passi si contano dalla moto, che con la freccia destra ne fa uno per pixel
FOTOGRAMMI = '''new Promise(k => { const f = F, lavoro = [], quando = [], z0 = performance.now(), x0 = x; K[39] = 1; F = t => { const a = performance.now(); f(t); lavoro.push(performance.now() - a); quando.push(t); if (performance.now() - z0 > 3000) { F = f; K[39] = 0; k({lavoro, quando, passi: x - x0}) } } })'''
# passi fatti in 10 secondi simulati a varie frequenze dello schermo; poi un'ora saltata tutta insieme (scheda in secondo piano) e il costo di un fotogramma dopo
TEMPO = '''(() => { requestAnimationFrame = () => 0; const f = F, hz = {}; K[39] = 1; for (const h of [30, 60, 90, 120, 144]) { const x0 = x, t0 = T; for (let i = 1; i <= 10 * h; i++) f(t0 + i * 1000 / h); hz[h] = (x - x0) / 10 } K = [];
  I(); const a = performance.now(); f(T + 36e5); const b = performance.now(); for (let i = 0; i < 200; i++) f(T + 9.2); w.getImageData(0, 0, 1, 1); return {passi_al_secondo_per_frequenza: hz, ora_saltata: {ms_per_recuperare: Math.round(b - a), coppie_di_missili: O.length, ms_per_fotogramma_dopo: +((performance.now() - b) / 200).toFixed(2)}} })()'''
testo = testo_dal_png(); med = lambda v: round(statistics.median(v), 1); R = dict(browser='edge', avvio={}, fluidita={})
with sync_playwright() as p:
    for freno, volte in ((1, 8), (4, 3), (6, 3)):
        ms = []
        for k in range(volte):
            b, pg, reg = apri(p, 'edge', PRIMO); cdp = pg.context.new_cdp_session(pg); cdp.send('Emulation.setCPUThrottlingRate', dict(rate=freno)); pg.goto(testo, wait_until='commit')
            while pg.evaluate('primo') is None: pg.wait_for_timeout(50)
            ms.append(round(pg.evaluate('primo')))
            if k < volte - 1: b.close()
        nome = 'processore pieno' if freno == 1 else f'processore rallentato {freno} volte'; R['versione'] = b.version; pg.wait_for_timeout(400); q = pg.evaluate(FOTOGRAMMI); salti = [y - x for x, y in zip(q['quando'], q['quando'][1:])]; durata = (q['quando'][-1] - q['quando'][0]) / 1000
        R['avvio'][nome] = dict(mediana_ms=round(statistics.median(ms)), prove_ms=ms); R['fluidita'][nome] = dict(fotogrammi_al_secondo=round(len(salti) / durata, 1), lavoro_per_fotogramma_ms=dict(mediana=round(statistics.median(q['lavoro']), 2), p95=round(sorted(q['lavoro'])[int(len(q['lavoro']) * .95)], 2)), intervallo_massimo_ms=round(max(salti), 1), passi_al_secondo=round(q['passi'] / durata, 1))
        if freno == 1:
            cdp.send('HeapProfiler.collectGarbage'); R['memoria_js_MB'] = round(pg.evaluate('performance.memory.usedJSHeapSize') / 1e6, 1); R |= pg.evaluate(TEMPO)
        print(nome, R['avvio'][nome], R['fluidita'][nome]); b.close()
R['originale'] = []
with tempfile.TemporaryDirectory() as t:
    c = estrai(t); modi = [[sys.executable]] + ([['uv', 'run', '--no-project', '--python', '3.10', '--with', 'pygame==2.1.2', 'python']] if shutil.which('uv') else [])
    for m in modi:
        for come in ('preciso', 'normale'):
            q = subprocess.run([*m, str(QUI / 'velocita.py'), c, come], capture_output=True, text=True)
            if q.stdout.strip(): R['originale'].append(json.loads(q.stdout.strip().splitlines()[-1])); print(R['originale'][-1])
            else: print('misura saltata:', m[0], come, q.stderr.strip()[-200:])
    if len(modi) == 1: print('uv non installato: manca la misura con pygame 2.1.2')
for k in ('memoria_js_MB', 'passi_al_secondo_per_frequenza', 'ora_saltata'): print(k, R[k])
hz = R['passi_al_secondo_per_frequenza']; sys.exit(salva('prestazioni', 'avvio, fluidita\', velocita\' e memoria', R, {'velocita\' entro il 3% di 107,5 passi al secondo': all(abs(q['passi_al_secondo'] / 107.5 - 1) < .03 for q in R['fluidita'].values()), 'velocita\' uguale da 30 a 144 Hz': max(hz.values()) - min(hz.values()) < .5, 'primo fotogramma entro 5 secondi anche con il processore 6 volte piu\' lento': all(q['mediana_ms'] < 5000 for q in R['avvio'].values())}))
