"""Costruisce il gioco e un solo simbolo. Non legge lo ZIP, né usa la rete."""
import argparse
import base64
import hashlib
import json
import re
import struct
import zlib
from pathlib import Path
from urllib.parse import quote, unquote
from importlib.metadata import version

import zopfli.zlib
import qr

ROOT = Path(__file__).resolve().parent
# L'ordine fa parte del codec. A parità di costo la rotazione della coda
# permette a ZXing Java di individuare il simbolo a tutte e sei le scale.
ALPHABET = '0123456789BCDEFGHIJKLMNOPQRSTUVWXYZ$*-.:A'
PARTS = {'scenario':'scenario.js', 'sprites':'sprites.js', 'audio':'audio/musica.js'}


def load(name):
    return (ROOT / name).read_text(encoding="utf-8").strip()


def compact(source):
    """Unione dei soli frammenti di codice. Le righe di commento sono autonome."""
    return ''.join(line.strip() for line in source.splitlines()
                   if not line.lstrip().startswith('//'))


def code():
    body = load('gioco.js')
    sizes = {}
    for key, name in PARTS.items():
        section = load(name)
        if not section.endswith(';'):
            section += ';'
        sizes[name] = len(compact(section).encode())
        marker = '/*@'+key+'*/'
        assert body.count(marker) == 1
        body = body.replace(marker, section)
    sizes['gioco.js'] = len(compact(body).encode()) - sum(sizes.values())
    return body, sizes


def zopfli_compress(source, rounds=50):
    # Flusso RFC 1950, compresi gli header e Adler-32. Il browser verifica il flusso.
    return zopfli.zlib.compress(source, numiterations=rounds)


def base41(data):
    """41³ > 65535. Una parola little-endian produce tre caratteri QR."""
    assert len(data) % 2 == 0
    abc = ALPHABET
    return ''.join(abc[n//1681]+abc[n//41%41]+abc[n%41]
                   for (n,) in struct.iter_unpack('<H', data))


def url(data):
    # Il ricevitore non fa richieste. Response converte la memoria in stream.
    # Uint16Array e' little-endian su Android ARM e sui desktop provati.
    text = base41(data)
    loader = (
        "new(Response)(new(Response)(Uint16Array.from('"+text+"'.match(/.../g),"
        "s=>[...s].reduce((n,c)=>n*41+'"+ALPHABET+"'.indexOf(c),0))).body.pipeThrough("
        "new(DecompressionStream)('deflate'))).text().then(eval)"
    )
    markup = '<body><script>'+loader+'</script>'
    # Un + letterale diventa spazio in alcuni decodificatori di URL.
    return ('data:text/html,' + quote(markup, safe="!$'()*,-./:;=@")).encode('ascii')


def unpack(payload):
    """Controllo inverso in Python, senza eseguire il codice recuperato."""
    html = unquote(payload.decode('ascii'))
    text = re.search(r"Uint16Array\.from\('([^']+)'", html)[1]
    d = ALPHABET.index
    data = b''.join(struct.pack('<H', d(a)*1681+d(b)*41+d(c))
                    for a,b,c in zip(*[iter(text)]*3, strict=True))
    assert url(data) == payload
    return zlib.decompress(data)


def write(name, data):
    (ROOT / name).write_bytes(data if isinstance(data,bytes) else data.encode('utf-8'))


def main(preview=False):
    source, sizes = code()
    write('sviluppo.html', '<!doctype html>\n<meta charset=utf-8>\n<body>\n<script>\n'+source+'\n</script>\n')
    packed = compact(source).encode()
    # Anche un solo byte di sintassi facoltativa cambia il parse ottimale.
    # Provando vari numeri di iterazioni si evitano padding e tagli runtime.
    candidates = []
    for suffix in (b'', b';', b'\n', b';\n', b' '):
        for n in (10, 35, 100):
            js = packed+suffix
            data = zopfli_compress(js, n)
            if not len(data) % 2:
                candidates.append((len(data), len(js), n, js, data))
    if not candidates:
        raise ValueError('Nessuna codifica di lunghezza pari. Variare le iterazioni.')
    _, length, n, js, data = min(candidates)
    sizes['gioco.js'] += length-len(packed)
    payload = url(data)
    assert unpack(payload) == js
    bits, parts = qr.segment(payload,40)
    raw_html = b'<body><script>'+js+b'</script>'
    plain64 = b'data:text/html;base64,'+base64.b64encode(raw_html)
    summary = dict(source_bytes=len(source.encode()), optimized_bytes=length,
                   modules_before_compression=sizes, deflate_zlib_9=len(zlib.compress(js,9)),
                   zopfli_version=version('zopfli'), zopfli_iterations=n,
                   deflate_with_zlib_header=len(data), base41_chars=3*len(data)//2,
                   loader_and_url_bytes=len(payload)-3*len(data)//2,
                   payload_bytes=len(payload), used_bits=bits, segments=parts,
                   js_sha256=hashlib.sha256(js).hexdigest(),
                   payload_sha256=hashlib.sha256(payload).hexdigest(),
                   alternatives=dict(html_base64_bytes=len(plain64),
                                     html_base64_bits=qr.segment(plain64,40)[0],
                                     deflate_base64_without_loader=len(base64.b64encode(data))))
    print(json.dumps(summary,indent=2))
    if preview:
        return
    qr.plan(payload)
    write('gioco.min.js',js)
    write('gioco.zlib',data)
    write('payload.txt',payload)
    write('build-report.json',json.dumps(summary,indent=2)+'\n')
    qr.generate(payload)
    qr.verify(payload)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--preview',action='store_true',help='Solo pagina di sviluppo e misure.')
    main(parser.parse_args().preview)
