"""Le stesse 120 simulazioni di lettura fatte da ChatGPT, con il suo strumento, sul QR di Claude.
Lo strumento non e' copiato ne' modificato: si usa chatgpt/stress.py del commit indicato, riconosciuto dall'impronta.
Uso: python stress/lettura.py   -> stress/rapporti/lettura.json"""
import json, pathlib, subprocess, sys, tempfile
import numpy as np
from PIL import Image
from comune import GIOCO, PAYLOAD, PNG, inizia, salva, sha

COMMIT = 'b99282fb3e3a33ef0765eb6dc374ac2518dcef7b'
STRUMENTO = {'stress.py': '5669baf877dba7d2213333b6239b2cc362e2089a430a5688b7b340ee9d8b0df1', 'qr.py': '4acc9c638016ae7ee28d983f6f3bb85e095154d56ffea4e1e0c970985ad3ec49'}   # di qr.py serve solo la funzione read()
LATI = (945, 756, 567, 378)

def prendi(nome):
    f = GIOCO.parent / 'chatgpt' / nome; dati = f.read_bytes() if f.exists() else b''
    if sha(dati) != STRUMENTO[nome]: dati = subprocess.run(['git', '-C', str(GIOCO), 'show', f'{COMMIT}:chatgpt/{nome}'], capture_output=True, check=True).stdout
    assert sha(dati) == STRUMENTO[nome], f'{nome} non e\' quello del commit {COMMIT[:7]}'
    return dati

def prova(png, titolo, bordo):
    with tempfile.TemporaryDirectory() as t:
        for n in STRUMENTO: (pathlib.Path(t) / n).write_bytes(prendi(n))
        if not isinstance(png, pathlib.Path): Image.fromarray(png).save(f'{t}/prova.png'); png = 'prova.png'
        r = subprocess.run([sys.executable, 'stress.py', str(png), str(PAYLOAD), '--json'], cwd=t, capture_output=True, text=True, encoding='utf8')
    if not r.stdout: sys.exit(r.stderr)
    R = json.loads(r.stdout); tot = {k: sum(len(x[k]) for x in R['risultati']) for k in ('esatto', 'non_letto', 'diverso')}
    print(f'\n{titolo}\n{"letture esatte su 10":22}' + ''.join(f'{l:>7} px' for l in LATI))
    for v in dict.fromkeys(x['vista'] for x in R['risultati']): print(f'{v:22}' + ''.join(f'{len(x["esatto"]):>10}' for x in R['risultati'] if x['vista'] == v))
    print(tot, '| prove', sum(tot.values()), '| esito dello strumento', r.returncode)
    return dict(totale=tot, prove=sum(tot.values()), esito_strumento=r.returncode, bordo_moduli=bordo, pixel_per_modulo={str(l): round(l / (177 + 2 * bordo), 2) for l in LATI}, **R)

if __name__ == '__main__':
    inizia('lettura')
    im = np.array(Image.open(PNG).convert('L')); modulo = im.shape[0] // (177 + 8)
    consegnato = prova(PNG, 'QR consegnato (bordo di 4 moduli)', 4)
    # il protocollo fissa il lato dell'immagine: con un bordo piu' stretto i moduli sono un po' piu' grandi. Qui il bordo e' di 6 moduli, come nel QR di ChatGPT
    pari = prova(np.pad(im, 2 * modulo, constant_values=255), 'Stesso QR con il bordo di 6 moduli', 6)
    sys.exit(salva('lettura', '120 letture simulate, protocollo 1 di ChatGPT', dict(consegnato=consegnato, con_bordo_di_6_moduli=pari), {'120 prove eseguite': consegnato['prove'] == 120, 'nessun dato errato': consegnato['totale']['diverso'] == 0}, strumento=dict(commit=COMMIT, sha256=STRUMENTO)))
