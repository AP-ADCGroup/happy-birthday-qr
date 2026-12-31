"""Come sono spesi i byte del QR, quanto rende la compressione e se il QR si ricostruisce identico dai sorgenti.
Lavora su una copia temporanea: i file del gioco non cambiano. Uso: python stress/spazio.py   -> stress/rapporti/spazio.json   (serve Node; scarica terser se manca)"""
import io, json, math, os, shutil, subprocess, sys, tempfile, zlib, pathlib
import numpy as np, zxingcpp
from PIL import Image
from playwright.sync_api import sync_playwright
from comune import GIOCO, PAYLOAD, PNG, apri, salva, sha
os.environ.update(SDL_VIDEODRIVER='dummy', PYGAME_HIDE_SUPPORT_PROMPT='1'); import pygame
from parita import estrai, scala
node = lambda *a, cwd: subprocess.run(a, cwd=cwd, capture_output=True, text=True, encoding='utf8', shell=sys.platform == 'win32' and a[0] == 'npm', check=True).stdout
bit = lambda seg: sum((4 + 16 + 8 * len(d)) if m == 'byte' else (4 + 14 + math.ceil(len(d) * 10 / 3)) for m, d in seg); MASSIMO = 2956 * 8

with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t); c = t / 'copia'
    for f in ('src', 'strumenti', 'sviluppo'): shutil.copytree(GIOCO / f, c / f)
    for f in ('build.mjs', 'package.json', 'package-lock.json'): shutil.copy(GIOCO / f, c)
    node('npm', 'ci', '--no-audit', '--no-fund', cwd=c)
    # ---- il QR consegnato si ricostruisce dai sorgenti?
    node('node', 'build.mjs', cwd=c); seg, M = json.loads((c / 'qr/segmenti.json').read_text('utf8')), json.loads((c / 'qr/misure.json').read_text('utf8')); identico = (c / 'qr/payload.txt').read_bytes() == PAYLOAD.read_bytes(); q = zxingcpp.read_barcodes(np.array(Image.open(PNG).convert('L')))[0]
    testo = (c / 'sviluppo/codice-compresso.txt').read_bytes(); (c / 'b.mjs').write_text("import z from 'zlib';import f from 'fs';const t=f.readFileSync('sviluppo/codice-compresso.txt');console.log(z.brotliCompressSync(t,{params:{[z.constants.BROTLI_PARAM_QUALITY]:11,[z.constants.BROTLI_PARAM_SIZE_HINT]:t.length}}).length)")
    d = zlib.compressobj(9, zlib.DEFLATED, -15); codice = dict(senza_compressione=len(testo), deflate=len(d.compress(testo) + d.flush()), brotli=int(node('node', 'b.mjs', cwd=c)), su_misura=M['testo_compresso_byte'], decodificatore_su_misura=len((c / 'src/avvio.js').read_text('utf8').strip()))
    # ---- quanto costerebbe la scatola 'mdat' che serve a Firefox? Solo una prova: niente di questo entra nel QR consegnato
    b = (c / 'build.mjs').read_text('utf8'); vecchi = "box('iprp', box('ipco', ispe, av1C), ipma))];", 'taglio = testa.length - 25;'; assert all(b.count(v) == 1 for v in vecchi)
    (c / 'build.mjs').write_text(b.replace(vecchi[0], "box('iprp', box('ipco', ispe, av1C), ipma)), ...u32(obu.length + 8), ...str('mdat')];").replace(vecchi[1], 'taglio = testa.length - 33;'), 'utf8'); node('node', 'build.mjs', cwd=c); nuovo, seg2 = (c / 'qr/payload.txt').read_text('utf8'), json.loads((c / 'qr/segmenti.json').read_text('utf8')); parte = {}
    with sync_playwright() as p:
        for n in ('edge', 'firefox'):
            br, pg, reg = apri(p, n); pg.goto(nuovo, wait_until='commit')
            try: pg.wait_for_function("typeof O != 'undefined' && O.length", polling=50, timeout=6000); parte[n] = True
            except Exception: parte[n] = False
            br.close()
    # ---- sagome e sfondo con formati comuni, a parita' di pixel o di qualita'
    F = np.array(json.loads((c / 'src/sprite.json').read_text()), np.uint8).reshape(137, 100); im = Image.fromarray(F, 'P'); im.putpalette([255, 0, 255, 0, 0, 0, 204, 170, 136, 255, 204, 102, 204, 136, 102, 204, 255, 255, 255, 119, 153, 255, 153, 119])
    def peso(i, f, **k): o = io.BytesIO(); i.save(o, f, **k); return len(o.getvalue()), o
    wp = peso(im.convert('RGB'), 'WEBP', lossless=True, quality=100, method=6); assert (np.array(Image.open(wp[1]).convert('RGB')) == np.array(im.convert('RGB'))).all()
    def sgonfia(x): z = zlib.compressobj(9, zlib.DEFLATED, -15, 9); return len(z.compress(x) + z.flush())
    insieme = dict(deflate_senza_contare_il_caricatore=min(sgonfia(testo + F.tobytes()), sgonfia(testo + np.packbits(np.unpackbits(F.reshape(-1, 1), axis=1)[:, 5:]).tobytes())), su_misura=round(M['testo_compresso_byte'] + M['sprite_compressi_byte'], 1)); insieme['su_misura_con_decodificatore'] = round(insieme['su_misura'] + codice['decodificatore_su_misura'], 1)
    sagome = dict(senza_compressione=math.ceil(13700 * 3 / 8), png=peso(im, 'PNG', optimize=True, bits=3)[0], webp_senza_perdita=wp[0], su_misura=M['sprite_compressi_byte'])
    pygame.display.set_mode((10, 10)); g = estrai(t / 'gioco'); V = Image.fromarray(pygame.surfarray.array3d(scala(pygame.image.load(f'{g}/img/sfondo.png'), (1000, 350))).swapaxes(0, 1)[:300, :780]); pygame.quit(); W = np.array(V).astype(float)
    psnr = lambda i: float(10 * np.log10(255 ** 2 / ((np.array(i.convert('RGB').resize((780, 300), Image.BILINEAR)).astype(float) - W) ** 2).mean())); mio = psnr(Image.open(c / 'sviluppo/sfondo.avif')); prove = []
    for w, h in ((512, 256), (390, 150), (312, 120), (260, 100), (195, 75), (156, 60), (130, 50)):
        for k in range(0, 60, 3): n, o = peso(V.resize((w, h), Image.BOX), 'WEBP', quality=k, method=6); prove.append((n, round(psnr(Image.open(o)), 2), f'{w}x{h}, qualita\' {k}'))
    webp = min(x for x in prove if x[1] >= mio); stessi = max((x for x in prove if x[0] <= 772), key=lambda x: x[1], default=None)
R = dict(qr=dict(versione=q.extra['Version'], correzione=q.ec_level, caratteri=len(q.text), bit_usati=bit(seg), bit_disponibili=MASSIMO, uso_percento=round(bit(seg) / MASSIMO * 100, 2), bit_liberi=MASSIMO - bit(seg)), ricostruzione_identica=identico, sha256_testo=sha(PAYLOAD.read_bytes()),
    byte_per_parte=dict(avvio_e_decodificatore=M['avvio_byte'], codice_musica_e_testata_immagine=M['testo_compresso_byte'], sagome=M['sprite_compressi_byte'], immagine_av1=M['immagine_av1_byte'], coda_del_contenitore=M['coda_grezza_byte'] - M['immagine_av1_byte']), originale_byte=9592719, rapporto=round(9592719 / math.ceil(bit(seg) / 8)),
    codice_byte=codice, sagome_byte=sagome, codice_e_sagome_insieme_byte=insieme, sfondo=dict(av1=dict(byte=772, psnr_db=round(mio, 2)), webp_con_la_stessa_qualita=dict(byte=webp[0], psnr_db=webp[1], come=webp[2]), webp_con_gli_stessi_byte=stessi and dict(byte=stessi[0], psnr_db=stessi[1], come=stessi[2])),
    prova_scatola_mdat=dict(nota='solo misurata su una copia, non e\' nel QR consegnato', bit_usati=bit(seg2), sta_nel_qr=bit(seg2) <= MASSIMO, bit_liberi=MASSIMO - bit(seg2), parte_in=parte))
for k, v in R.items(): print(k, v)
salva('spazio', 'uso dello spazio, compressione e ricostruzione del QR', R)
