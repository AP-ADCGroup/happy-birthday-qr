"""Il testo del QR arriva al browser per strade diverse, e qualcuna lo ritocca. Il gioco parte sempre?
Prova le forme che il testo puo' prendere su iPhone e su Android in Edge, Firefox e WebKit (il motore di Safari), senza rete e senza pezzi sostituiti.
Controlla anche le regole che servono a Comandi Rapidi e alla Fotocamera dell'iPhone. NON prova iOS: quelle app non girano su questo computer.
Uso: python stress/strade.py   -> stress/rapporti/strade.json"""
import re, sys, time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote, quote_plus, unquote, unquote_plus
from playwright.sync_api import sync_playwright
from comune import apri, inizia, salva, scena_visibile, testo_dal_png

testo = testo_dal_png(); inizia('strade')
# "Cerca sul web": la Fotocamera passa il testo a Safari come x-web-search://?..., Safari lo mette nell'indirizzo del motore di ricerca e lo rilegge da li'
camera = 'x-web-search://?' + quote(testo, safe=''); ricerca = 'https://www.google.com/search?q=' + quote_plus(unquote(camera.split('?', 1)[1])); barra = unquote_plus(ricerca.split('q=', 1)[1])
FORME = {
    'come sta nel QR (Comandi Rapidi, Incolla e naviga)': testo,
    'con uno spazio davanti e un a capo in fondo (copia e incolla)': f' {testo}\n',
    'riletto dalla barra dopo una ricerca': barra,
    'con < e > al posto di %3C e %3E (come lo mostrano alcune barre)': unquote(testo),
}

def prova(nome):
    r, b = {}, None
    with sync_playwright() as p:
        for forma, t in FORME.items():                                         # un browser solo, ma un profilo nuovo ogni volta
            b, pg, reg = apri(p, nome, browser=b); via = time.time(); pg.goto(t, wait_until='commit')
            while not (parte := pg.evaluate("typeof O != 'undefined' && O.length > 0 && T > 0")) and time.time() - via < 10: pg.wait_for_timeout(50)
            x0 = pg.evaluate('x') if parte else None; pg.keyboard.down('ArrowRight'); pg.wait_for_timeout(300); pg.keyboard.up('ArrowRight')
            r[forma] = dict(parte=parte, si_guida=bool(parte and pg.evaluate('x') > x0), scena_visibile=scena_visibile(pg), richieste_esterne=reg['richieste_esterne']); print(nome, b.version, '|', forma, '|', r[forma], f'| {time.time() - via:.1f} s'); pg.context.close()
        return b.version, r

BROWSER = ('edge', 'firefox', 'webkit')
with ThreadPoolExecutor(3) as ex: esiti = dict(zip(BROWSER, ex.map(prova, BROWSER)))
versioni, R = {n: e[0] for n, e in esiti.items()}, {n: e[1] for n, e in esiti.items()}
chiaro = re.sub(r'\d{1000,}', '', testo)                                       # tutto tranne le cifre
K = {f'parte, si vede e si guida in {n}, in tutte le {len(FORME)} forme': all(v['parte'] and v['si_guida'] and v['scena_visibile'] and not v['richieste_esterne'] for v in q.values()) for n, q in R.items()}
K |= {'e\' un indirizzo valido (RFC 3986), senza spazi: Comandi Rapidi lo apre senza doverlo correggere': bool(re.fullmatch(r"data:text/html,([\w.~!$&'()*+,;=:@/-]|%[0-9A-F]{2})+", testo, re.A)),
      'oltre 4.000 caratteri: la Fotocamera dell\'iPhone lo tratta come testo da copiare, e non come un indirizzo da rifiutare': len(testo) > 4000,
      'nessun punto: nessuna app ci puo\' riconoscere il nome di un sito': '.' not in testo,
      'dopo una ricerca il testo e\' ancora identico': barra == testo,
      'contiene la @ che serve alla fotocamera Samsung': '@' in chiaro}
sys.exit(salva('strade', 'il gioco parte con tutte le forme che il testo del QR prende per strada', dict(testo=dict(caratteri=len(testo), in_chiaro=chiaro, lunghezza_indirizzo_di_ricerca=len(ricerca)), versioni=versioni, browser=R), K))
