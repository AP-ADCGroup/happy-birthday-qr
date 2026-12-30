"""Confronto passo per passo tra main.py nel backup e il codice letto dal PNG.

Da chatgpt/ eseguire "python parita.py". Sono opzionali --zip e
--browser. Non usa i sorgenti della replica, l'HTML di sviluppo o payload.txt.
I tempi sono simulati. Si verifica la logica fino alla quota y=300 inclusa.
"""
import argparse
import ast
import hashlib
import json
from pathlib import Path
from random import Random
from types import SimpleNamespace
from zipfile import ZipFile

from PIL import Image
from playwright.sync_api import sync_playwright
import zxingcpp


ROOT = Path(__file__).resolve().parent
MAIN_SHA256 = "26b9050c260c2ee70b871c66397ea62363f1db916ebcbeef27e0ca55d17a74a9"
SEME = 20221001
# I bit da 0 a 3 corrispondono alle frecce sinistra, su, destra e giù.
SX, SU, DX, GIU = 1, 2, 4, 8
PERCORSO = [
    (SU, 100), (DX, 910), (GIU, 150), (SX, 1050), (SU, 370), (DX | GIU, 250),
    (0, 500), (SX | DX, 150), (SU | GIU, 150), (SX | SU, 200),
    (DX | GIU, 200), (DX, 800), (SX, 800), (GIU, 120), (0, 250),
]


def impronta(dati):
    return hashlib.sha256(dati).hexdigest()


def verifica_originale(archivio):
    """Ammette soltanto il file esaminato. Nessun import né avvio dell'app."""
    with ZipFile(archivio) as zipfile:
        codice = zipfile.read("HappyBirthday^3^/main.py")
    if impronta(codice) != MAIN_SHA256:
        raise ValueError("main.py diverso dal backup verificato. Test interrotto.")
    albero = ast.parse(codice)
    selezione = []
    for nodo in albero.body:
        if isinstance(nodo, (ast.ClassDef, ast.FunctionDef)):
            if nodo.name in ("init", "ob_class", "draw"):
                selezione.append(nodo)
        if isinstance(nodo, ast.Assign) and isinstance(nodo.targets[0], ast.Name):
            if nodo.targets[0].id in ("vel_ob", "fps"):
                selezione.append(nodo)
    ciclo, = [n for n in albero.body if isinstance(n, ast.While)]

    def compila(istruzioni):
        return compile(ast.Module(body=istruzioni, type_ignores=[]), "main.py", "exec")

    # Il corpo del while è una singola iterazione. Restano intatti scroll(),
    # ouch(), space(), le letture dei tasti e la creazione degli ostacoli.
    return compila(selezione), compila(ciclo.body)


def sequenza_python(archivio, estrazioni, comandi):
    definizioni, passo = verifica_originale(archivio)
    tasti = [False] * 4
    missile = SimpleNamespace(get_width=lambda: 80)
    disegnati = []
    numeri = iter(estrazioni)
    generati = []

    def randint(minimo, massimo):
        # Stesse frazioni in [0,1) nei due motori, estremi di randint inclusi.
        n = minimo + int(next(numeri) * (massimo - minimo + 1))
        generati.append(n)
        return n

    def blit(oggetto, posizione):
        if oggetto is missile and -80 < posizione[0] < 780:
            disegnati.append(list(posizione))

    def restart():
        raise AssertionError("Riavvio inatteso nell'originale prima di superare y=300")

    ambiente = dict(
        __name__="riferimento", __builtins__={"__build_class__": __build_class__},
        pygame=SimpleNamespace(event=SimpleNamespace(get=lambda: ()),
                               key=SimpleNamespace(get_pressed=lambda: tasti),
                               K_LEFT=0, K_UP=1, K_RIGHT=2, K_DOWN=3),
        frame=SimpleNamespace(blit=blit), frame_update=lambda: None,
        random=SimpleNamespace(randint=randint), restart=restart,
        bike=SimpleNamespace(get_width=lambda: 100), obstacle=missile,
        background=None, street=None, cake=None,
    )
    exec(definizioni, ambiente)
    ambiente["init"]()

    def stato():
        # Il secondo missile finisce a x+150+80. Quando esce a sinistra la
        # coppia non potrà rientrare. Si conservano invece quelle ancora a destra.
        coppie = [[o.x, o.y] for o in ambiente["obstacles"] if o.x > -230]
        return [ambiente["bikex"], ambiente["bikey"], ambiente["streetx"],
                coppie, disegnati.copy(), len(generati)]

    traccia = [stato()]
    for comando in comandi:
        tasti[:] = [bool(comando & bit) for bit in (SX, SU, DX, GIU)]
        disegnati.clear()
        exec(passo, ambiente)
        traccia.append(stato())
    return traccia, generati, ambiente["fps"]


def decodifica():
    png = (ROOT / "HappyBirthday.png").read_bytes()
    from io import BytesIO
    with Image.open(BytesIO(png)) as immagine:
        qr, = zxingcpp.read_barcodes(immagine.convert("L"), formats=zxingcpp.BarcodeFormat.QRCode)
    url = qr.bytes.decode("ascii")
    if not url.startswith("data:text/html,"):
        raise ValueError("Il simbolo non contiene il documento HTML atteso")
    return url, impronta(png)


def sequenza_qr(url, estrazioni, comandi, canale):
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel=canale)
        pagina = browser.new_page(offline=True)
        errori, richieste = [], []
        pagina.on("pageerror", lambda e: errori.append(str(e)))
        pagina.on("request", lambda r: richieste.append(r.url.split(":", 1)[0]))
        pagina.add_init_script("""
            window.requestAnimationFrame = () => 0;
            window.indiceTest = 0;
            Math.random = () => (%s)[window.indiceTest++];
        """ % json.dumps(estrazioni))
        pagina.goto(url)
        pagina.wait_for_function("typeof F == 'function'", polling=50, timeout=10000)
        # Il primo F(t) disegna lo stato iniziale senza far avanzare il gioco.
        # L'osservatore di M conserva la vera chiamata di disegno di ogni missile.
        traccia = pagina.evaluate("""comandi => {
            const risultati = [], missile = M;
            let visibili = [];
            window.M = (a,b) => {
                if (a > -80 && a < 780) visibili.push([a,b]);
                missile(a,b);
            };
            const registra = () => risultati.push([
                x, y, h, O.filter(p => p[0] > -230).map(p => [...p]), visibili, indiceTest
            ]);
            registra();
            for (const comando of comandi) {
                for (let i=0; i<4; i++) k[37+i] = !!(comando & (1<<i));
                visibili = [];
                F(t+5);
                registra();
            }
            return risultati;
        }""", comandi)
        versione = browser.version
        browser.close()
        if errori or set(richieste) - {"data"}:
            raise RuntimeError(f"Errori o richieste inattese: {errori}, {richieste}")
    return traccia, versione


def riepilogo(traccia, generati):
    """Conta sovrapposizioni di rettangoli, senza dedurre urti dai soli pixel."""
    passi = traccia[1:]
    ascisse, ordinate, strada, coppie, missili, _ = zip(*passi)
    sovrapposti = sum(any(a < x+100 and x < a+80 and b < y+52 and y < b+80
                          for a, b in visibili)
                      for x, y, _, _, visibili, _ in passi)
    return {
        "passi_confrontati": len(passi),
        "stati_incluso_iniziale": len(traccia),
        "intervallo_x": [min(ascisse), max(ascisse)],
        "intervallo_y": [min(ordinate), max(ordinate)],
        "passi_a_y_300": ordinate.count(300),
        "passi_con_moto_interamente_fuori_schermo": sum(
            x <= -100 or x >= 780 or y <= -52 for x, y in zip(ascisse, ordinate)
        ),
        "passi_con_rettangoli_moto_missile_sovrapposti": sovrapposti,
        "posizioni_strada_distinte": len(set(strada)),
        "ritorni_strada_a_zero": strada.count(0),
        "coppie_generate": len(generati)//2,
        "prime_posizioni_generate": list(zip(generati[:8:2], generati[1:8:2])),
        "massimo_coppie_confrontate_per_passo": max(map(len, coppie)),
        "disegni_missili_in_campo_confrontati": sum(map(len, missili)),
        "sha256_traccia_comune": impronta(json.dumps(traccia, separators=(",", ":")).encode()),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zip", type=Path, default=ROOT.parent / "originale" / "HappyBirthday^3^.zip")
    parser.add_argument("--browser", default="msedge")
    args = parser.parse_args()
    comandi = [maschera for maschera, durata in PERCORSO for _ in range(durata)]
    rng = Random(SEME)
    # Prima le quattro combinazioni estreme, poi estrazioni deterministiche.
    alto = 1 - 2**-53
    estrazioni = [0, 0, alto, alto, 0, alto, alto, 0] + [rng.random() for _ in range(128)]
    attesi, generati, fps = sequenza_python(args.zip, estrazioni, comandi)
    url, hash_png = decodifica()
    osservati, versione = sequenza_qr(url, estrazioni, comandi, args.browser)
    for indice, (a, b) in enumerate(zip(attesi, osservati, strict=True)):
        if a != b:
            raise AssertionError(f"Passo {indice}, Python {a}, QR {b}")
    report = {
        "esito": "Tutti gli stati confrontati coincidono",
        "sha256_main_py": MAIN_SHA256, "sha256_png": hash_png,
        "sha256_payload_letto": impronta(url.encode("ascii")),
        "canale": args.browser, "versione": versione,
        "fps_nominali_originale": fps, "passo_simulato_ms": 5, "seme": SEME,
        "campi": ["x", "y", "streetx", "coppie con x > -230", "coordinate disegnate "
                  "dei missili con -80 < x < 780", "numero di estrazioni casuali"],
        "limiti": ("Tasti campionati e tempi simulati, stesse frazioni per le estrazioni. "
                   "Non misura velocità reale, eventi fisici, pixel, suono o riavvio."),
        **riepilogo(attesi, generati),
    }
    out = ROOT / "confronto" / "parita.json"
    out.parent.mkdir(exist_ok=True)
    testo = json.dumps(report, indent=2, ensure_ascii=False)
    out.write_text(testo + "\n", encoding="utf-8")
    print(testo)


if __name__ == "__main__":
    main()
