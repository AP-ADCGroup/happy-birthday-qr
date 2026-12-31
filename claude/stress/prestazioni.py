"""Avvio, fluidita', velocita' e memoria in Edge, anche con il processore rallentato come su un telefono piu' lento, e velocita' vera dell'originale.
Uso: python stress/prestazioni.py   -> stress/rapporti/prestazioni.json      (con 'uv' installato misura l'originale anche con pygame 2.1.2)"""
import json, shutil, statistics, subprocess, sys, tempfile
from playwright.sync_api import sync_playwright
from comune import QUI, apri, salva, testo_dal_png
from parita import estrai
PRIMO = "(() => { const r = requestAnimationFrame; primo = null; requestAnimationFrame = f => r(t => { if (f === window.F) primo ??= performance.now(); f(t) }) })();"
# durata del lavoro di ogni fotogramma e intervallo fra i fotogrammi, per 3 secondi
FOTOGRAMMI = '''new Promise(k => { const f = F, lavoro = [], quando = [], z0 = performance.now(), T0 = T; F = t => { const a = performance.now(); f(t); lavoro.push(performance.now() - a); quando.push(t); if (performance.now() - z0 > 3000) { F = f; k({lavoro, quando, passi: (T - T0) / 9.3}) } } })'''
# passi fatti in 10 secondi simulati a varie frequenze dello schermo; poi un'ora saltata tutta insieme (scheda in secondo piano) e il costo di un fotogramma dopo
TEMPO = '''(() => { requestAnimationFrame = () => 0; const f = F, hz = {}; for (const h of [30, 60, 90, 120, 144]) { const T0 = T, t0 = T; for (let i = 1; i <= 10 * h; i++) f(t0 + i * 1000 / h); hz[h] = Math.round((T - T0) / 9.3) / 10 }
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
        for come in ('preciso', 'normale'): R['originale'].append(json.loads(subprocess.run([*m, str(QUI / 'velocita.py'), c, come], capture_output=True, text=True).stdout.strip().splitlines()[-1])); print(R['originale'][-1])
for k in ('memoria_js_MB', 'passi_al_secondo_per_frequenza', 'ora_saltata'): print(k, R[k])
salva('prestazioni', 'avvio, fluidita\', velocita\' e memoria', R)
