"""Quanto assomiglia all'originale: citta', strada, sagome e musica, misurate sui file del 2022 e sul gioco avviato dal testo letto dal PNG.
Uso: python stress/fedelta.py   -> stress/rapporti/fedelta.json e stress/immagini/confronto.webp"""
import base64, io, os, sys, tempfile
import cv2, miniaudio, numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
from scipy import ndimage, signal
from comune import QUI, apri, inizia, salva, testo_dal_png
from parita import estrai, originale, replica, scala
inizia('fedelta'); AVVII, SR = 5, 24000                                                           # le finestre accese cambiano a ogni avvio: si fa la media

# ---- originale: stesse immagini ridimensionate come fa main.py, e canzone in mono a 24 kHz
os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy', PYGAME_HIDE_SUPPORT_PROMPT='1'); import pygame
with tempfile.TemporaryDirectory() as t:
    c = estrai(t); pygame.display.set_mode((780, 400)); L = lambda n, m=None: scala(i, m) if (i := pygame.image.load(f'{c}/img/{n}.png').convert_alpha()) and m else i
    rgb, alfa = lambda s: pygame.surfarray.array3d(s).swapaxes(0, 1).astype(float), lambda s: pygame.surfarray.array_alpha(s).T
    O = dict(sfondo=rgb(L('sfondo', (1000, 350)))[:300, :780], strada=rgb(L('street'))[:100, :780], moto=L('moto2', (100, 52)), missile=L('obstacle', (80, 80)), torta=L('cake', (50, 50))); O = {k: v if isinstance(v, np.ndarray) else (rgb(v), alfa(v)) for k, v in O.items()}
    mp3 = open(f'{c}/song.mp3', 'rb').read(); info = miniaudio.mp3_get_info(mp3); stereo = np.array(miniaudio.decode(mp3, nchannels=2, sample_rate=SR).samples, np.int16).reshape(-1, 2) / 32768; pygame.quit()
# ---- replica: la tavola dei disegni e la musica come le prepara il gioco
TAVOLA = "(() => { const t = document.createElement('canvas'); t.width = 900; t.height = 600; t.getContext('2d').drawImage(s, 0, 0); return t.toDataURL().split(',')[1] })()"
SUONO = "new Promise(k => { const f = new FileReader; f.onload = () => k(f.result.split(',')[1]); f.readAsDataURL(new Blob([d])) })"
tavole = []
with sync_playwright() as p:
    for k in range(AVVII):
        b, pg, _ = apri(p, 'edge'); pg.goto(testo_dal_png()); pg.wait_for_function("typeof O != 'undefined'", timeout=20000); tavole.append(np.array(Image.open(io.BytesIO(base64.b64decode(pg.evaluate(TAVOLA)))).convert('RGBA')).astype(float))
        if k == 0: suono, durata = np.frombuffer(base64.b64decode(pg.evaluate(SUONO)), np.float32).astype(float), pg.evaluate('B.duration')
        b.close()

# ---- immagini
grigio = lambda a: a @ [.299, .587, .114]; psnr = lambda a, b: float(10 * np.log10(255 ** 2 / ((a - b) ** 2).mean())); g = lambda a: ndimage.gaussian_filter(a, 1.5, truncate=3.5)
def ssim(a, b): a, b = grigio(a), grigio(b); m, n = g(a), g(b); return float((((2 * m * n + 6.5025) * (2 * (g(a * b) - m * n) + 58.5225)) / ((m * m + n * n + 6.5025) * (g(a * a) - m * m + g(b * b) - n * n + 58.5225))).mean())
def blocchi(a, n=20): h, w = a.shape[0] // n, a.shape[1] // n; return cv2.cvtColor((a[:h * n, :w * n].reshape(h, n, w, n, 3).mean((1, 3)) / 255).astype(np.float32), cv2.COLOR_RGB2LAB)
def voto(a, b): e = np.sqrt(((blocchi(a) - blocchi(b)) ** 2).sum(-1)); return dict(psnr_db=round(psnr(a, b), 2), ssim=round(ssim(a, b), 3), errore_medio_su_255=round(float(abs(a - b).mean()), 1), colore_dei_blocchi_deltaE=round(float(e.mean()), 1))
media = lambda v: {k: round(float(np.mean([x[k] for x in v])), 3) for k in v[0]}
citta = [t[:300, :780, :3] for t in tavole]; strade = [t[300:400, :780, :3] for t in tavole]; tinta = lambda a: np.broadcast_to(a.mean((0, 1)), a.shape); sfocata = np.stack([ndimage.gaussian_filter(O['sfondo'][..., k], 6) for k in range(3)], -1)
T = tavole[0]; S = dict(moto=T[400:452, :100], missile=T[452:487, :80], torta=T[487:537, :50]); O['missile'] = O['missile'][0][23:58], O['missile'][1][23:58]; sagome = {}
for k, m in S.items():
    a, v = O[k][1] > 127, m[..., 3] > 127; sagome[k] = dict(sovrapposizione_IoU=round(float((a & v).sum() / (a | v).sum()), 4), pixel_diversi=int((a != v).sum()), pixel_della_sagoma=int(a.sum()), errore_medio_colore_su_255=round(float(abs(O[k][0] - m[..., :3])[a & v].mean()), 1), **(lambda e: dict(errore_massimo_colore=int(e.max()), pixel_con_errore_oltre_11=int((e > 11).sum())))(abs(O[k][0] - m[..., :3]).max(-1)[a & v & (O[k][1] == 255)]))
giallo = lambda a: [int(i) for i in np.nonzero((a[:, :300, 0] - a[:, :300, 2]).mean(1) > 40)[0][[0, -1]]]
immagini = dict(avvii=AVVII, citta=media([voto(O['sfondo'], x) for x in citta]), citta_confronti=dict(tinta_unita=voto(O['sfondo'], tinta(O['sfondo'])), originale_sfocato_sigma_6=voto(O['sfondo'], sfocata)), strada=media([voto(O['strada'], x) for x in strade]),
    strada_dettagli=dict(colore_medio=dict(originale=[round(x) for x in O['strada'].mean((0, 1))], replica=[round(x) for x in strade[0].mean((0, 1))]), grana_deviazione=dict(originale=round(float(grigio(O['strada'])[70:].std()), 1), replica=round(float(grigio(strade[0])[70:].std()), 1)), righe_della_linea_gialla=dict(originale=giallo(O['strada']), replica=giallo(strade[0]))), sagome=sagome)
FERMO = 189; comandi = [2 | 4] * 60 + [2] * 60 + [0] * 80; fa, fb = originale(comandi, [.1, .5] * 9, [FERMO])[FERMO]['foto'], replica(comandi, [.1, .5] * 9, [FERMO])[FERMO]['foto']
immagini['fotogramma_intero'] = dict(passo=FERMO, **voto(fa.astype(float), fb.astype(float))); (QUI / 'immagini').mkdir(exist_ok=True); Image.fromarray(np.vstack([fa, np.full((12, 780, 3), 255, np.uint8), fb])).save(QUI / 'immagini/confronto.webp', quality=88, method=6)

# ---- musica
canz = stereo.mean(1); n = min(len(canz), len(suono)); x, y = canz[:n], np.clip(suono[:n], -1, 1); lato = (stereo[:, 0] - stereo[:, 1]) / 2; rms = lambda v: float(np.sqrt((v ** 2).mean()))
def attacchi(v): s = np.abs(signal.stft(v, SR, nperseg=1024, noverlap=1024 - 120)[2]); return np.maximum(np.diff(np.log1p(100 * s), axis=1), 0).sum(0)
ax, ay = attacchi(x), attacchi(y); ax, ay = ax - ax.mean(), ay - ay.mean(); rit = range(-60, 61); cor = [float((ax[max(0, -r):len(ax) - max(0, r)] * ay[max(0, r):len(ay) - max(0, -r)]).sum() / np.sqrt((ax ** 2).sum() * (ay ** 2).sum())) for r in rit]
NOTE, CICLO, FRASI = '00205.4.00207.5.00c95542aa957.5.', [], {}                           # la melodia scritta in src/gioco.js: semitoni sopra il do, '.' = nota tenuta
for j in range(96):
    k = (j >> 2) % 12; k -= 4 if k > 7 else 0; e = NOTE[k * 4 + j % 4]
    if e != '.': FRASI.setdefault(j >> 2, []).append(len(CICLO)); CICLO.append(((7 + j - [0, .25, 1, .5][j % 4]) / 2.1 + .5, int(e, 36)))
FINE = {t: min(.22, (CICLO[i + 1][0] if i + 1 < len(CICLO) else t + 1) - t) for i, (t, _) in enumerate(CICLO)}      # si ascolta ogni nota fino all'inizio della successiva
def nota(v, t, base=523.25): w = v[int((t + .01) * SR):int((t + FINE[t]) * SR)]; w = w * np.hanning(len(w)); f = np.arange(len(w)) / SR; return [int(i) for i in np.argsort([-abs((w * np.exp(-2j * np.pi * base * 2 ** (s / 12) * f)).sum()) for s in range(13)])]      # dalla piu' forte
sentite = {k: [nota(v, t) for t, _ in CICLO] for k, v in dict(originale=x, replica=y).items()}; giuste = {k: sum(v[0] == s for v, (_, s) in zip(q, CICLO)) for k, q in sentite.items()}; prime_due = {k: sum(s in v[:2] for v, (_, s) in zip(q, CICLO)) for k, q in sentite.items()}
NOMI = 'do do# re re# mi fa fa# sol sol# la la# si do2'.split(); coperte = [f'{t:.2f} s: attesa {NOMI[s]}, piu\' forte {NOMI[v[0]]}' for v, (t, s) in zip(sentite['replica'], CICLO) if v[0] != s]; frasi_sovrapposte = sum(any(sentite['replica'][i][0] != CICLO[i][1] for i in q) for q in FRASI.values())
satura = lambda j: bool((abs(suono[int((j / 8.4 + .5) * SR):int((j / 8.4 + .52) * SR)]) > 1).any())      # colpo j della batteria: supera il volume massimo?
batteria = dict(rullante=f'{sum(satura(j) for j in range(4, 401, 8))} colpi su {len(range(4, 401, 8))}', cassa=f'{sum(satura(j) for j in range(0, 401, 8))} colpi su {len(range(0, 401, 8))}'); caso = float(np.mean([sum(v[0] == (s + q) % 13 for v, (_, s) in zip(sentite['originale'], CICLO)) for q in range(1, 13)]))
def croma(v): f, _, s = signal.stft(v, SR, nperseg=8192, noverlap=6144); ok = (f > 130) & (f < 2100); pc = np.round(12 * np.log2(f[ok] / 261.63)).astype(int) % 12; m = np.abs(s[ok]); return np.stack([m[pc == q].sum(0) for q in range(12)])
cx, cy = croma(x), croma(y); cos = lambda a, b: float(np.mean((a * b).sum(0) / (np.linalg.norm(a, axis=0) * np.linalg.norm(b, axis=0) + 1e-9)))
def bande(v): f, q = signal.welch(v, SR, nperseg=4096); return {k: 10 * np.log10(q[(f >= a) & (f < b)].sum() + 1e-15) for k, (a, b) in BANDE.items()}
BANDE = {'bassi 30-150 Hz': (30, 150), 'medio-bassi 150-500 Hz': (150, 500), 'medi 500-2000 Hz': (500, 2000), 'acuti 2-6 kHz': (2000, 6000), 'altissimi 6-12 kHz': (6000, 12000)}; bx, by = bande(x), bande(y)
musica = dict(durata_s=dict(originale=round(info.duration, 3) if info.duration else round(len(canz) / SR, 3), replica=round(durata, 3)), campionamento_hz=dict(originale=info.sample_rate, replica=SR), canali=dict(originale=info.nchannels, replica=1, parte_stereo_dell_originale=round(rms(lato) / rms(canz), 3)),
    volume_medio_rms=dict(originale=round(rms(x), 3), replica=round(rms(suono), 3)), campioni_oltre_il_massimo=dict(numero=int((abs(suono) > 1).sum()), percentuale=round(float((abs(suono) > 1).mean() * 100), 3), picco=round(float(abs(suono).max()), 2), colpi_tagliati=batteria, nell_originale=int((abs(stereo) >= 1).sum())),
    attacchi=dict(ritardo_ms=round(list(rit)[int(np.argmax(cor))] * 120 / SR * 1000), somiglianza=round(max(cor), 2)), melodia=dict(note=len(CICLO), nota_attesa_piu_forte_in=giuste, nota_attesa_fra_le_due_piu_forti=prime_due, a_caso_nell_originale=round(caso, 1), frasi_con_due_note_sovrapposte=f'{frasi_sovrapposte} su {len(FRASI)}', note_coperte_dalla_precedente_nella_replica=coperte),
    somiglianza_armonica_0_1=dict(replica=round(cos(cx, cy), 2), replica_un_semitono_sopra=round(cos(cx, np.roll(cy, 1, 0)), 2)), differenza_di_volume_per_banda_db={k: round(float(by[k] - bx[k]), 1) for k in BANDE})
for t, r in (('immagini', immagini), ('musica', musica)):
    print('==', t); [print('  ', k, v) for k, v in r.items()]
sys.exit(salva('fedelta', 'fedelta\' grafica e musicale rispetto ai file del 2022', dict(immagini=immagini, musica=musica), {'sagome uguali almeno al 99%': all(q['sovrapposizione_IoU'] > .99 for q in sagome.values()), 'ciclo musicale della stessa durata': abs(musica['durata_s']['originale'] - musica['durata_s']['replica']) < .01,
    'ogni nota della melodia e\' la piu\' forte': giuste['replica'] == len(CICLO), 'nessun campione oltre il volume massimo': not musica['campioni_oltre_il_massimo']['numero']}))
