"""Come sono spesi i byte del QR, quanto rende la compressione e se il QR si ricostruisce identico dai sorgenti.
Lavora su una copia temporanea: i file del gioco non cambiano. Uso: python stress/spazio.py   -> stress/rapporti/spazio.json   (serve Node; scarica terser e le sue dipendenze)"""
import io, json, math, os, pathlib, shutil, subprocess, sys, tempfile
import numpy as np, zopfli.zlib, zxingcpp
from PIL import Image
from comune import GIOCO, PAYLOAD, PNG, inizia, salva, sha
os.environ.update(SDL_VIDEODRIVER='dummy', PYGAME_HIDE_SUPPORT_PROMPT='1'); import pygame
from parita import estrai, scala
node = lambda *a, cwd: subprocess.run(a, cwd=cwd, capture_output=True, text=True, encoding='utf8', shell=sys.platform == 'win32' and a[0] == 'npm', check=True).stdout
bit = lambda seg: sum((4 + 16 + 8 * len(d)) if m == 'byte' else (4 + 14 + math.ceil(len(d) * 10 / 3)) for m, d in seg); MASSIMO = 2956 * 8

def copia(c):
    """Una copia dei sorgenti con cui si puo' ricostruire il testo del QR senza toccare quelli veri."""
    for f in ('src', 'strumenti', 'sviluppo'): shutil.copytree(GIOCO / f, c / f)
    for f in ('build.mjs', 'package.json', 'package-lock.json', 'genera_qr.py'): shutil.copy(GIOCO / f, c)
    node('npm', 'ci', '--no-audit', '--no-fund', cwd=c)

if __name__ == '__main__':
    inizia('spazio')
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t); c = t / 'copia'; copia(c)
        # ---- il QR consegnato si ricostruisce dai sorgenti?
        node('node', 'build.mjs', cwd=c); seg, M = json.loads((c / 'qr/segmenti.json').read_text('utf8')), json.loads((c / 'qr/misure.json').read_text('utf8')); identico = (c / 'qr/payload.txt').read_bytes() == PAYLOAD.read_bytes(); q = zxingcpp.read_barcodes(np.array(Image.open(PNG).convert('L')))[0]
        # ---- codice e sagome: compressore su misura contro formati comuni. DEFLATE con zopfli, che cerca il risultato piu' piccolo
        testo = (c / 'sviluppo/codice-compresso.txt').read_bytes(); F = np.array(json.loads((c / 'src/sprite.json').read_text()), np.uint8).reshape(137, 100); tre = np.packbits(np.unpackbits(F.reshape(-1, 1), axis=1)[:, 5:]).tobytes()
        deflate = lambda x: len(zopfli.zlib.compress(x, numiterations=100)) - 6      # senza i 6 byte di intestazione e controllo di zlib
        (c / 'b.mjs').write_text('''import z from 'zlib'; import f from 'fs'; import { Codificatore } from './strumenti/cm.mjs'; const t = f.readFileSync('sviluppo/codice-compresso.txt'), solo = x => { const c = new Codificatore(); let s = ''; for (const h of x) { c.simbolo(h.charCodeAt(), 7, j => [0, 1, 2, 3, 4].map(n => [j, s.slice(s.length - Math.min(n, s.length))])); s += h } return c.bit / 8 };
const x = t.toString(), i = x.indexOf('";') + 2; console.log(JSON.stringify({brotli: z.brotliCompressSync(t, {params: {[z.constants.BROTLI_PARAM_QUALITY]: 11, [z.constants.BROTLI_PARAM_SIZE_HINT]: t.length}}).length, testata: solo(x) - solo(x.slice(i))}))''', 'utf8'); N = json.loads(node('node', 'b.mjs', cwd=c))
        im = Image.fromarray(F, 'P'); im.putpalette([255, 0, 255, 0, 0, 0, 204, 170, 136, 255, 204, 102, 204, 136, 102, 204, 255, 255, 255, 119, 153, 255, 153, 119]); decodificatore = round(M['avvio_byte'] - len((seg[0][1] + seg[2][1]).split('X=')[0] + '</script/@>'), 1)      # i due stadi, senza la pagina che li contiene
        def peso(i, f, **k): o = io.BytesIO(); i.save(o, f, **k); return len(o.getvalue()), o
        wp = peso(im.convert('RGB'), 'WEBP', lossless=True, quality=100, method=6); assert (np.array(Image.open(wp[1]).convert('RGB')) == np.array(im.convert('RGB'))).all()
        codice = dict(senza_compressione=len(testo), deflate=deflate(testo), brotli=N['brotli'], su_misura=M['testo_compresso_byte']); sagome = dict(senza_compressione=math.ceil(13700 * 3 / 8), png=peso(im, 'PNG', optimize=True, bits=3)[0], webp_senza_perdita=wp[0], su_misura=M['sprite_compressi_byte'])
        insieme = dict(deflate_senza_il_codice_per_aprirlo=min(deflate(testo + F.tobytes()), deflate(F.tobytes() + testo), deflate(testo + tre), deflate(tre + testo)), su_misura_con_il_decodificatore=round(M['testo_compresso_byte'] + M['sprite_compressi_byte'] + decodificatore, 1), decodificatore=decodificatore)
        # ---- sfondo: AV1 contro WebP a parita' di qualita', contenitori compresi
        pygame.display.set_mode((10, 10)); g = estrai(t / 'gioco'); V = Image.fromarray(pygame.surfarray.array3d(scala(pygame.image.load(f'{g}/img/sfondo.png'), (1000, 350))).swapaxes(0, 1)[:300, :780]); pygame.quit(); W = np.array(V).astype(float)
        psnr = lambda i: float(10 * np.log10(255 ** 2 / ((np.array(i.convert('RGB').resize((780, 300), Image.BILINEAR)).astype(float) - W) ** 2).mean())); mio = psnr(Image.open(c / 'sviluppo/sfondo.avif')); prove = []
        for w in range(150, 330, 10):
            for h in {round(w / 2.6), round(w / 2.4), round(w / 2.2)}:
                r = V.resize((w, h), Image.BOX)
                for k in range(0, 24, 2): n, o = peso(r, 'WEBP', quality=k, method=6); prove.append((n, round(psnr(Image.open(o)), 2), f'{w}x{h}, qualita\' {k}'))
        webp = min(x for x in prove if x[1] >= round(mio, 2))
    usati = bit(seg); R = dict(qr=dict(versione=q.extra['Version'], correzione=q.ec_level, caratteri=len(q.text), bit_usati=usati, bit_disponibili=MASSIMO, uso_percento=round(usati / MASSIMO * 100, 2), bit_liberi=MASSIMO - usati), ricostruzione_identica=identico, sha256_testo=sha(PAYLOAD.read_bytes()),
        byte_per_parte=dict(avvio_e_decodificatore=M['avvio_byte'], codice_musica_e_testata_immagine=M['testo_compresso_byte'], sagome=M['sprite_compressi_byte'], immagine_av1=M['immagine_av1_byte'], coda_del_contenitore=M['coda_grezza_byte'] - M['immagine_av1_byte']), originale_byte=9592719, rapporto=round(9592719 / (usati / 8)),
        codice_byte=codice, sagome_byte=sagome, codice_e_sagome_insieme_byte=insieme, sfondo=dict(av1=dict(byte=round(M['coda_grezza_byte'] + N['testata']), di_cui_immagine=M['immagine_av1_byte'], psnr_db=round(mio, 2)), webp_con_la_stessa_qualita=dict(byte=webp[0], psnr_db=webp[1], come=webp[2], combinazioni_provate=len(prove))))
    for k, v in R.items(): print(k, v)
    sys.exit(salva('spazio', 'uso dello spazio, compressione e ricostruzione del QR', R, {'il QR si ricostruisce identico dai sorgenti': identico, 'il testo sta in un QR 40-L': usati <= MASSIMO}))
