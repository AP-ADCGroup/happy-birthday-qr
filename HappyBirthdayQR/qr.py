"""Crea, legge e collauda l'unico QR di Happy Birthday<3.

python qr.py             genera e verifica
python qr.py verify      verifica gli artefatti già presenti
python qr.py decode      recupera decoded.txt e gioca.html dal solo PNG, senza Segno

I percorsi sono relativi alla cartella di questo file.
"""
import argparse
import hashlib
import io
import json
from importlib.metadata import version
from pathlib import Path
from urllib.parse import unquote_to_bytes

ROOT = Path(__file__).resolve().parent
PNG = ROOT / "HappyBirthday.png"
SVG = ROOT / "HappyBirthday.svg"
PAYLOAD = ROOT / "payload.txt"
DECODED = ROOT / "decoded.txt"
BORDER = 6                     # moduli bianchi per lato
PIXELS = 20                    # pixel per modulo nel PNG
DPI = 600
PITCH = 25.4 * PIXELS / DPI    # millimetri


def segment(payload, qr_version):
    """Costo minimo in bit, incluse intestazioni ma prima del terminatore.

    Per un segmento da i a j il costo è testata + ceil((j-i)*p/q).
    A parità di i modulo q basta conservare il miglior costo parziale
    moltiplicato per q e diminuito di i*p. Si provano così 1+2+3
    candidati per carattere, anche su lunghe sequenze alfanumeriche.
    """
    from segno import consts as c
    from segno.encoder import version_range

    group = version_range(qr_version)
    modes = [
        ("byte", c.MODE_BYTE, None, 8, 1),
        ("alphanumeric", c.MODE_ALPHANUMERIC, c.ALPHANUMERIC_CHARS, 11, 2),
        ("numeric", c.MODE_NUMERIC, b"0123456789", 10, 3),
    ]
    candidates = {name: {} for name, *_ in modes}
    cost = [(0, 0, None, None)]  # bit, numero segmenti, indice precedente, modo
    for i, char in enumerate(payload):
        best = None
        for name, mode, alphabet, p, q in modes:
            starts = candidates[name]
            if alphabet is not None and char not in alphabet:
                starts.clear()
                continue
            start = (cost[i][0] * q - i * p, cost[i][1], i)
            rem = i % q
            if rem not in starts or start < starts[rem]:
                starts[rem] = start
            header = 4 + c.CHAR_COUNT_INDICATOR_LENGTH[mode][group]
            for value, count, previous in starts.values():
                bits = header + (value + (i + 1) * p + q - 1) // q
                option = (bits, count + 1, previous, name)
                if best is None or option < best:
                    best = option
        cost.append(best)
    parts = []
    end = len(payload)
    while end:
        bits, _, begin, name = cost[end]
        parts.append(dict(mode=name, start=begin, length=end-begin, bits=bits-cost[begin][0]))
        end = begin
    return cost[-1][0], parts[::-1]


def plan(payload):
    """Cerca la minima versione QR standard a correzione L."""
    from segno import consts as c
    from segno.encoder import version_range

    if not payload or not payload.isascii():
        raise ValueError("È richiesto un payload ASCII non vuoto.")
    for low, high in ((1, 9), (10, 26), (27, 40)):
        # Limite inferiore assoluto anche codificando tutto come numeri.
        if len(payload) * 10 > 3 * c.SYMBOL_CAPACITY[high][c.ERROR_LEVEL_L]:
            continue
        used, parts = segment(payload, high)
        for v in range(low, high+1):
            cap = c.SYMBOL_CAPACITY[v][c.ERROR_LEVEL_L]
            if used > cap:
                continue
            budget = lambda mode: cap - 4 - c.CHAR_COUNT_INDICATOR_LENGTH[mode][version_range(v)]
            return dict(version=v, correction="L", segments=parts, used_bits=used,
                        capacity_bits=cap, available_bits=cap-used,
                        utilization_percent=round(100*used/cap, 4),
                        max_byte_only=budget(c.MODE_BYTE)//8,
                        max_alphanumeric_only=budget(c.MODE_ALPHANUMERIC)*2//11,
                        max_numeric_only=budget(c.MODE_NUMERIC)*3//10)
    raise ValueError("Payload troppo grande per un solo QR 40-L.")


def generate(payload):
    import segno
    from segno import consts as c

    layout = plan(payload)
    modes = dict(byte=c.MODE_BYTE, alphanumeric=c.MODE_ALPHANUMERIC, numeric=c.MODE_NUMERIC)
    blocks = [(payload[s["start"]:s["start"]+s["length"]], modes[s["mode"]])
              for s in layout["segments"]]
    symbol = segno.make_qr(blocks, version=layout["version"], error="L", boost_error=False)
    symbol.save(str(PNG), border=BORDER, scale=PIXELS, dpi=DPI)
    symbol.save(str(SVG), border=BORDER, scale=PITCH, unit="mm", light="white")


def read(image):
    """ZXing-C++ usa ricerca e allineamento normali anche sugli originali."""
    import zxingcpp
    hits = zxingcpp.read_barcodes(image, formats=zxingcpp.BarcodeFormat.QRCode)
    if len(hits) > 1:
        raise ValueError("Trovati più QR nella stessa immagine.")
    return hits[0] if hits else None


def salva_lettura(raw):
    """Esporta il testo letto e il documento, senza interpretarne il JS."""
    DECODED.write_bytes(raw)
    if raw.startswith(b"data:text/html,"):
        (ROOT / "gioca.html").write_bytes(unquote_to_bytes(raw.split(b",",1)[1]))


def decode():
    """Recupero dal solo PNG. Nessun uso del payload sorgente o del generatore."""
    from PIL import Image
    with Image.open(PNG) as image:
        code = read(image.convert("L"))
    if not code:
        raise ValueError("QR non leggibile nel PNG.")
    salva_lettura(code.bytes)
    return code.bytes


def simulated_scans(png, side):
    """Prove sintetiche. Restituisce nome, pixel per modulo nominali, immagine."""
    import cv2
    import numpy as np

    cv2.setNumThreads(1)
    for scale in (8, 5, 4, 3, 2, 1.5, 1):
        n = round(side*scale)
        yield "resize", scale, cv2.resize(png, (n, n), interpolation=cv2.INTER_AREA)

    # Stampa a 300 dpi con allargamento dell'inchiostro di un punto per lato.
    w = side * 10
    ink = cv2.resize(png, (w, w), interpolation=cv2.INTER_AREA)
    ink = cv2.erode(ink, np.ones((3, 3), np.uint8))
    ink = cv2.GaussianBlur(ink, (5, 5), 0.8)
    yield "print300", 10, ink

    corners = np.float32([[0, 0], [1, 0], [1, 1], [0, 1]]) * (w-1)
    rng = np.random.default_rng(2022)
    for tilt, quad in [
        ("mild", [[.08, .04], [1.01, .10], [1.06, 1.04], [.03, .99]]),
        ("oblique", [[.22, .04], [.97, .15], [1.08, 1.06], [.03, .92]]),
    ]:
        for scale in (8, 6, 5, 4, 3, 2):
            n = round(side*scale*1.1)
            warp = cv2.getPerspectiveTransform(corners, np.float32(quad)*(side*scale))
            scan = cv2.warpPerspective(ink, warp, (n, n), borderValue=255)
            scan = cv2.GaussianBlur(scan, (5, 5), 0.72)
            # Carta e nero imperfetti, luce laterale, rumore del sensore e JPEG.
            luminance = np.linspace(.92, .61, n, dtype=np.float32)
            raw = 18 + scan * luminance + rng.normal(0, 4, scan.shape)
            pixels = np.clip(raw, 0, 255).astype(np.uint8)
            ok, jpg = cv2.imencode(".jpg", pixels, [cv2.IMWRITE_JPEG_QUALITY, 85])
            if not ok:
                raise ValueError("Impossibile simulare la compressione JPEG.")
            yield tilt, scale, cv2.imdecode(jpg, cv2.IMREAD_GRAYSCALE)


def verify(payload):
    import cv2
    import numpy as np
    from PIL import Image
    import resvg_py

    report = plan(payload)
    modules = 17 + 4*report["version"]
    side = modules + 2*BORDER
    with Image.open(PNG) as image:
        png = np.array(image.convert("L"))
    if png.shape != (side*PIXELS, side*PIXELS):
        raise ValueError("Dimensione PNG errata.")
    vector = resvg_py.svg_to_bytes(svg_path=str(SVG), dpi=DPI, skip_system_fonts=True)
    svg = np.array(Image.open(io.BytesIO(vector)).convert("L"))
    if not np.array_equal(png, svg):
        raise ValueError("La rasterizzazione SVG a 600 dpi differisce dal PNG.")

    checks = []
    def check(name, scale, image, required=False):
        result = read(image)
        if result is None and required:
            raise ValueError(f"{name} non decodificabile.")
        if result and result.bytes != payload:
            raise ValueError(f"{name} ha restituito dati diversi dall'originale.")
        checks.append(dict(test=name, pixels_per_module=scale,
                           width=image.shape[1], height=image.shape[0],
                           result="exact" if result else "unread"))
        return result

    original = check("PNG", PIXELS, png, True)
    check("SVG", PIXELS, svg, True)
    if int(original.extra["Version"]) != report["version"] or original.ec_level != "L":
        raise ValueError("Versione o livello letti diversi dal previsto.")
    for test in simulated_scans(png, side):
        check(*test)
    # Un'altra implementazione, con due algoritmi di localizzazione diversi.
    # Si evita di passare al decoder le coordinate note del quadrato.
    resized = cv2.resize(png, (5*side, 5*side), interpolation=cv2.INTER_AREA)
    opencv = dict(pixels_per_module=5)
    for detector in (cv2.QRCodeDetector, cv2.QRCodeDetectorAruco):
        decoded, points, _ = detector().detectAndDecode(resized)
        if decoded and decoded.encode("utf-8") != payload:
            raise ValueError(f"{detector.__name__} ha restituito dati diversi.")
        outcome = "exact" if decoded else ("unread" if points is not None else "undetected")
        opencv[detector.__name__] = outcome
    print("OpenCV", opencv)
    salva_lettura(original.bytes)
    if DECODED.read_bytes() != payload:
        raise ValueError("Copia decodificata differente.")
    report.update(
        mask=original.extra["DataMask"], payload_bytes=len(payload),
        exact_text=original.text == payload.decode("ascii"),
        sha256={path.name: hashlib.sha256(path.read_bytes()).hexdigest()
                for path in (PAYLOAD, DECODED, PNG, SVG)},
        modules=modules, border_modules=BORDER, total_modules=side,
        png_pixels=side*PIXELS, dpi=DPI, module_mm=round(PITCH, 6), print_mm=round(side*PITCH, 3),
        packages={lib:version(lib) for lib in
                  ("segno", "zxing-cpp", "pillow", "resvg-py", "numpy", "opencv-python-headless")},
        simulated=True, physical_test=False, checks=checks, opencv=opencv,
        exact_count=sum(t["result"] == "exact" for t in checks), total_count=len(checks),
    )
    (ROOT / "qr-report.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8", newline="\n")
    print(f"QR {report['version']}-L, {len(payload)} byte, {report['used_bits']}/{report['capacity_bits']} bit.")
    print(f"Letture esatte: {report['exact_count']}/{len(checks)} inclusi PNG e SVG.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("action", choices=["build", "verify", "decode"], default="build", nargs="?")
    action = parser.parse_args().action
    if action == "decode":
        print(f"Recuperati {len(decode())} byte in {DECODED.name}.")
    else:
        source = PAYLOAD.read_bytes()
        if action == "build":
            generate(source)
        verify(source)
