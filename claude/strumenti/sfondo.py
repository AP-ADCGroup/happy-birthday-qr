"""Codifica lo sfondo visibile (780x300, gia' scalato come faceva pygame) in un fotogramma AV1 4:4:4,
provando piu' risoluzioni e parametri, e tiene il migliore (PSNR) sotto il limite di byte.
Uso: python sfondo.py <bg.png> <uscita.obu> <byte massimi> [rapido]
     python sfondo.py <bg.png> <uscita.obu> src/sfondo.json   -> rifa' la stessa identica immagine, con i parametri scritti nel file"""
import sys, subprocess, struct, json, tempfile, itertools
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
src, out, come = sys.argv[1:4]; rifai = come.endswith('.json'); lim = 9999 if rifai else int(come)
tmp = tempfile.mkdtemp(); T = Image.open(src).convert('RGB').crop((0, 0, 780, 300)); T.save(f'{tmp}/t.png'); T = np.array(T).astype(float)
def scatole(d, a, b):
    while a < b:
        n, t = struct.unpack('>I4s', d[a:a+8]); yield t, a + 8, a + n; a += n
def prova(p):
    w, h, crf, extra = p; f = f'{tmp}/{w}_{h}_{crf}_{abs(hash(extra))}.avif'
    r = subprocess.run(['ffmpeg','-v','error','-y','-i',f'{tmp}/t.png','-vf',f'scale={w}:{h}:flags=area:out_color_matrix=bt709:out_range=pc,format=yuv444p','-frames:v','1','-c:v','libaom-av1','-still-picture','1','-cpu-used','0','-threads','1','-crf',str(crf),'-b:v','0','-aom-params',extra,f], capture_output=True, text=True)
    if r.returncode: return None
    d = open(f, 'rb').read(); obu = next(d[a:b] for t, a, b in scatole(d, 0, len(d)) if t == b'mdat')
    i = d.find(b'av1C'); subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-vf','scale=780:300:flags=bicubic,format=rgb24',f+'.png'])
    A = np.array(Image.open(f + '.png').convert('RGB')).astype(float); return len(obu), 10*np.log10(255**2/((A-T)**2).mean()), p, obu, list(d[i+4:i+8])
# larghezza e altezza con byte basso < 0x80, come richiesto dal contenitore ridotto (vedi build.mjs)
W = (320, 336, 352, 368, 512, 528, 544, 560); X = [f'tune={u}{x}' for u in ('ssim', 'psnr') for x in ('', ':sb-size=64', ':enable-cdef=0', ':enable-cdef=0:enable-restoration=0', ':enable-cdef=0:sb-size=64:enable-restoration=0', ':enable-cdef=0:sb-size=64:enable-restoration=0:enable-angle-delta=0', ':enable-palette=0:enable-intrabc=0:sb-size=64', ':quant-b-adapt=1', ':enable-chroma-deltaq=1', ':sharpness=2', ':enable-cdef=0:enable-restoration=0:aq-mode=0')]
casi = [tuple(json.load(open(come))['parametri'])] if rifai else [(w, 256, q, x) for w in W for q in (63,) for x in X]
with ThreadPoolExecutor(8) as ex: ris = [r for r in ex.map(prova, casi) if r]
ris.sort(key=lambda r: r[0])
for r in ris[:16]: print(r[0], round(r[1], 2), r[2], '' if not r[0] & 128 else '(dimensione non ammessa)')
ok = sorted((r for r in ris if r[0] <= lim and not r[0] & 128), key=lambda r: -r[1])
n, p, par, obu, av1c = ok[0]; open(out, 'wb').write(obu); json.dump(dict(w=par[0], h=par[1], av1c=av1c, byte=n, psnr=round(p, 2), parametri=par), open(out[:-3] + 'json', 'w'), indent=1); print('scelto', n, round(p, 2), par)
