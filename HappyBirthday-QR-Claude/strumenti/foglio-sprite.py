"""Estrae dagli originali (scalati con lo stesso pygame.transform.scale) il foglio sprite 100x137 a 8 colori.
Uso: python foglio-sprite.py <cartella con bike.png ob.png cake.png> <uscita.json>"""
import sys, json, numpy as np
from PIL import Image
ref, out = sys.argv[1:3]
A = lambda n: np.array(Image.open(f'{ref}/{n}.png').convert('RGBA')).astype(int)
PAL = np.array([[0,0,0],[204,170,136],[255,204,102],[204,136,102],[204,255,255],[255,119,153],[255,153,119]])
F = np.zeros((137, 100), int)
F[0:52, 0:100] = A('bike')[..., 3] > 127
F[52:87, 0:80] = A("ob")[23:58, :, 3] > 127
c = A('cake'); d = ((c[..., None, :3] - PAL) ** 2).sum(-1).argmin(-1) + 1
F[87:137, 0:50] = np.where(c[..., 3] > 127, d, 0)
o = A('ob')[..., 3]; r = np.nonzero((o > 127).any(1))[0]; print('righe missile', r[0], r[-1], 'pixel moto', F[:52].sum(), 'missile', F[52:87].sum(), 'torta colori', np.bincount(F[87:137, :50].ravel()))
json.dump(F.ravel().tolist(), open(out, 'w'))
# pixel di bordo semitrasparenti (alfa 48..207): possono valere 0 o 1 senza differenze visibili; build sceglie il piu' economico
amb = np.zeros((137, 100), int); a1, a2 = A('bike')[..., 3], A('ob')[23:58, :, 3]
amb[0:52] = (a1 > 47) & (a1 < 208); amb[52:87, :80] = (a2 > 47) & (a2 < 208)
json.dump(np.nonzero(amb.ravel())[0].tolist(), open(out.replace('.json', '-bordi.json'), 'w')); print('pixel di bordo ambigui', int(amb.sum()))
