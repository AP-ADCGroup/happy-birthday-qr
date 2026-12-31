"""Prova il gioco recuperato dal solo PNG, senza sorgenti né file ausiliari.

python collaudo.py                         Edge
python collaudo.py msedge firefox webkit   tutti i motori di prova

Per ripetere la prova bastano questo script, il proprio HappyBirthday.png,
un browser di prova, Pillow, zxing-cpp e Playwright. Il contesto è offline.
"""
import argparse
import base64
import hashlib
import json
import sys
from pathlib import Path
from urllib.parse import unquote_plus, unquote_to_bytes

from PIL import Image
import zxingcpp
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent


def recupera():
    with Image.open(ROOT / 'HappyBirthday.png') as png:
        qr, = zxingcpp.read_barcodes(png, formats=zxingcpp.BarcodeFormat.QRCode)
    assert qr.text.encode('ascii') == qr.bytes
    assert qr.text.startswith("data:text/html,")
    return qr.text


def url_base64(url):
    """Trasformazione manuale alternativa. Non simula il riconoscimento di iOS."""
    testo = url.removeprefix('data:text/html,')
    html = unquote_to_bytes(testo)
    assert unquote_plus(testo).encode() == html
    assert html.startswith(b'<body><script>') and html.endswith(b'</script>')
    return 'data:text/html;base64,' + base64.b64encode(html).decode('ascii')


def apri(browser, url, mobile, controllato, richieste, errori):
    contesto = browser.new_context(offline=True, has_touch=True, is_mobile=mobile,
                                  viewport=dict(width=850, height=350))
    contesto.on('request', lambda r: richieste.append(r.url.split(':',1)[0]))
    contesto.on('weberror', lambda e: errori.append(str(e.error)))
    pagina = contesto.new_page()
    if controllato:
        # Solo nella seconda prova. Il clock avanza su richiesta e osserviamo
        # cosa viene realmente inviato ad AudioBufferSourceNode.start.
        pagina.add_init_script("""
        window.requestAnimationFrame = () => 0;
        window.avvii = [];
        if (typeof AudioBufferSourceNode !== 'undefined') {
            const originale = AudioBufferSourceNode.prototype.start;
            AudioBufferSourceNode.prototype.start = function(...args) {
                avvii.push(this);
                return originale.apply(this, args);
            };
        }
        """)
    pagina.goto(url)
    pagina.wait_for_function('typeof F=="function" && !!document.querySelector("canvas")',
                             polling=40, timeout=10000)
    assert pagina.title() == 'Happy Birthday<3'
    assert pagina.evaluate('[j.width,j.height]') == [780,400]
    return pagina


def prova_reale(browser, url, mobile, richieste, errori):
    # Nessun codice iniettato prima dell'esecuzione del payload.
    p = apri(browser, url, mobile, False, richieste, errori)
    assert p.evaluate('G.data.some(v=>v>0) && T.data.some(v=>v>0)')
    primo = p.evaluate('JSON.stringify(O)')
    p.wait_for_function('s=>JSON.stringify(O)!=s', arg=primo, timeout=3000)
    dimensioni = []
    schermi = [(850,350),(390,820)]
    if browser.browser_type.name == 'webkit':
        # Dimensioni di iPhone 11, senza simulare la barra di Safari o la fotocamera.
        schermi.extend([(414,896),(896,414)])
    for w,h in schermi:
        p.set_viewport_size(dict(width=w,height=h))
        p.wait_for_timeout(200)
        i,j,x,y,a,b,fit = p.evaluate("""() => {
            const canvas = document.querySelector('canvas'), r = canvas.getBoundingClientRect();
            return [visualViewport.width,visualViewport.height,r.x,r.y,r.width,r.height,
                    getComputedStyle(canvas).objectFit]
        }""")
        assert abs(x)<=1 and abs(y)<=1 and abs(a-i)<=1 and abs(b-j)<=1 and fit=='contain'
        dimensioni.append(dict(viewport=[w,h], css=[i,j], canvas=[x,y,a,b], object_fit=fit))
    p.set_viewport_size(dict(width=850,height=350))
    p.keyboard.down('ArrowRight')
    p.wait_for_function('x>12', timeout=3000)
    p.keyboard.up('ArrowRight')
    p.keyboard.down('ArrowDown')
    p.wait_for_function('y>300',timeout=3000)
    p.keyboard.up('ArrowDown')
    p.touchscreen.tap(200,150)
    p.wait_for_function('y==250 && x==1',timeout=3000)
    offline = p.evaluate('!navigator.onLine')
    p.context.close()
    return dict(clock='requestAnimationFrame',offline_context=True,
                navigator_offline=offline, first_load='ok', layouts=dimensioni,
                keyboard='ok', bottom_stop='ok', touch_restart='ok')


def prova_controllata(browser, url, mobile, richieste, errori):
    p = apri(browser, url, mobile, True, richieste, errori)
    run = p.evaluate
    def passi(n):
        run('n=>{while(n>0){let m=Math.min(n,20);F(t+5*m);n-=m}}',n)
    def stato():
        return run('[x,y,h,O]')
    assert stato()[:3]==[1,250,0] and run('avvii.length')==0
    # CDP è disponibile solo su Chromium. Firefox e WebKit usano il mouse
    # per i PointerEvent del trascinamento e il tap per il riavvio.
    usa_cdp = browser.browser_type.name == 'chromium'
    if usa_cdp:
        cdp = p.context.new_cdp_session(p)
        def dito(tipo, x=0, y=0):
            cdp.send('Input.dispatchTouchEvent',dict(type=tipo,
                     touchPoints=[] if tipo=='touchEnd' else [dict(x=x,y=y)]))
        dito('touchStart',300,170)
        dito('touchMove',360,125)
        p.wait_for_function('k[38] && k[39]',polling=20,timeout=2000)
        passi(16)
        dito('touchEnd')
    else:
        p.mouse.move(300,170)
        p.mouse.down()
        p.mouse.move(360,125)
        passi(16)
        p.mouse.up()
    assert stato()[:3]==[17,234,-48], stato()
    passi(24)
    assert stato()[:3]==[17,234,-120]
    passi(1)
    assert stato()[2]==0
    p.keyboard.down('ArrowLeft')
    p.keyboard.down('ArrowDown')
    passi(16)
    p.keyboard.up('ArrowLeft')
    p.keyboard.up('ArrowDown')
    assert stato()[:2]==[1,250]
    # Attraversamento, estremi di randint, soglia stretta e secondo missile.
    run('Math.random=()=>0')
    run('I()')
    assert stato()[3]==[[800,150]]
    run('Math.random=()=>.999999999')
    run('x=100;y=160;O=[[150,160]]')
    passi(1)
    assert stato()[3]==[[147,160]]
    passi(1)
    assert stato()[3]==[[144,160],[947,200]]
    passi(80)
    assert stato()[:2]==[100,160] and stato()[3][0]==[-96,160]
    run('I()')
    p.keyboard.down('ArrowUp')
    p.keyboard.down('ArrowLeft')
    passi(260)
    p.keyboard.up('ArrowUp')
    p.keyboard.up('ArrowLeft')
    assert stato()[:2]==[-259,-10]
    run('I()')
    p.keyboard.down('ArrowDown')
    passi(50)
    assert stato()[1]==300
    foto = run('j.toDataURL()')
    passi(1)
    assert stato()[1]==301
    p.keyboard.up('ArrowDown')
    pausa = stato()
    passi(200)
    assert stato()==pausa and run('j.toDataURL()')==foto
    p.keyboard.press('Space')
    assert stato()==[1,250,0,[[950,200]]]
    audio = verifica_audio(browser, p)
    p.context.close()
    return dict(clock='5 ms / tick', drag='CDP touch' if usa_cdp else 'mouse',
                drag_16_steps=[17,234,-48], road_period=41, random_bounds='ok',
                spawn_threshold='ok', crossing='ok', free_top_left='ok',
                bottom_boundary=[300,301], same_pixels_after_pause=True,
                space_restart='ok', audio=audio)


def verifica_audio(browser, p):
    # WebKit di Playwright per Windows può essere compilato senza Web Audio.
    # L'assenza di entrambe le API è distinta da un errore di riproduzione.
    if (sys.platform == 'win32' and browser.browser_type.name == 'webkit'
            and p.evaluate("typeof AudioContext=='undefined' && typeof AudioBufferSourceNode=='undefined'")):
        return dict(state='unavailable', reason='No Web Audio in Playwright WebKit for Windows')
    p.wait_for_function('avvii.length==1 && avvii[0].context.currentTime>0',
                        polling=30,timeout=3500)
    audio = p.evaluate("""() => {
        let s=avvii[0], b=s.buffer, d=b.getChannelData(0), peak=0, sum=0;
        for(let v of d){peak=Math.max(peak,Math.abs(v));sum+=v*v}
        return {starts:avvii.length, loop:s.loop, rate:b.sampleRate,
                samples:d.length, channels:b.numberOfChannels, duration:b.duration,
                peak, rms:Math.sqrt(sum/d.length), state:s.context.state}
    }""")
    assert audio['loop'] and audio['starts']==1 and audio['samples']==128000
    assert audio['state']=='running' and .01<audio['rms']<audio['peak']<1
    return audio


def main(names):
    url = recupera()
    report = dict(input='HappyBirthday.png',size=len(url), sha256=hashlib.sha256(url.encode()).hexdigest(),
                  injection='page.goto(data URL)', device='desktop headless', browsers={})
    with sync_playwright() as pw:
        for name in names:
            requests, errors = [], []
            mobile = name!='firefox'
            if name == 'webkit':
                browser = pw.webkit.launch()
            elif name == 'firefox':
                browser = pw.firefox.launch()
            else:
                browser = pw.chromium.launch(channel=name)
            print(name,browser.version,flush=True)
            tests = dict(version=browser.version, mobile_emulation=mobile,
                         fresh=prova_reale(browser,url,mobile,requests,errors),
                         controlled=prova_controllata(browser,url,mobile,requests,errors),
                         request_schemes=requests, errors=errors)
            if name == 'webkit':
                tests['base64'] = prova_reale(browser,url_base64(url),mobile,requests,errors)
            browser.close()
            assert not set(requests)-{'data'} and not errors, (requests,errors)
            report['browsers'][name]=tests
            print('OK',name,tests['controlled']['audio'])
    (ROOT/'test-browser.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('browser',nargs='*',default=['msedge'])
    main(parser.parse_args().browser)
