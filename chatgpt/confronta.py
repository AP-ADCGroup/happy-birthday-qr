"""Inventario del backup e confronto visivo riproducibile, interamente locale.

Esempi da chatgpt/
    python confronta.py
    python confronta.py --zip ../originale/HappyBirthday^3^.zip --senza-disco
    python confronta.py --cartella "D:/Backup/HappyBirthday^3^" --browser chromium

L'archivio viene letto in memoria. Non si estrae né si esegue main.py, che
tenterebbe di installare pygame con pip. La funzione riferimento() ripete le
operazioni Pygame del sorgente sul medesimo stato passato alla versione Canvas.
Le immagini e le statistiche vengono scritte esclusivamente in confronto/.
"""
import argparse
import base64
import hashlib
import io
import json
import os
from pathlib import Path
import sys
from zipfile import ZipFile

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
import numpy as np
from PIL import Image
import pygame
from playwright.sync_api import sync_playwright


QUI = Path(__file__).resolve().parent
OUT = QUI / "confronto"
NOME = "HappyBirthday^3^"
DISCO = Path(r"H:\Disco C\0.ProgrammiScaricati--Iso")
GIOCO = ("main.py", "song.mp3", "img/moto2.png", "img/obstacle.png",
         "img/cake.png", "img/sfondo.png", "img/street.png")
STATO = [1, 250, -3, [[400, 160]]]  # x, y, streetx e posizioni DOPO scroll()


def misura(dati):
    return {"byte": len(dati), "sha256": hashlib.sha256(dati).hexdigest()}


def riepilogo(indice):
    """Impronta ripetibile dei contenuti, senza timestamp o directory vuote."""
    manifest = json.dumps(indice, sort_keys=True, separators=(",", ":")).encode()
    return {
        "file": len(indice),
        "byte": sum(f["byte"] for f in indice.values()),
        "sha256_inventario": hashlib.sha256(manifest).hexdigest(),
        "byte_gioco": sum(indice[k]["byte"] for k in GIOCO if k in indice),
        "risorse_e_sorgenti": {
            k: v for k, v in indice.items() if not k.startswith(("venv/", ".idea/"))
        },
    }


def inventario(args):
    """Confronta tutti i file, compresi quelli del venv e dell'IDE."""
    originale, risorse = {}, {}
    with ZipFile(args.zip) as zipfile:
        for voce in zipfile.infolist():
            if voce.is_dir():
                continue
            nome = voce.filename.removeprefix(NOME + "/")
            dati = zipfile.read(voce)
            originale[nome] = misura(dati)
            if nome in GIOCO and nome.endswith(".png"):
                risorse[nome] = dati
    if mancanti := set(GIOCO) - originale.keys():
        raise ValueError(f"Archivio incompleto, mancano {sorted(mancanti)}")
    report = {
        "zip": misura(args.zip.read_bytes()),
        "zip_decompresso": riepilogo(originale),
        "zip_esterno": None,
        "cartella_esterna": None,
    }
    if not args.senza_disco:
        if args.zip_esterno.is_file():
            report["zip_esterno"] = misura(args.zip_esterno.read_bytes())
            report["zip_identici"] = report["zip"] == report["zip_esterno"]
        if args.cartella.is_dir():
            esterno = {
                file.relative_to(args.cartella).as_posix(): misura(file.read_bytes())
                for file in sorted(args.cartella.rglob("*")) if file.is_file()
            }
            report["cartella_esterna"] = riepilogo(esterno)
            report["gioco_identico"] = all(originale[k] == esterno.get(k) for k in GIOCO)
            report["differenze"] = {
                k: {"zip": originale.get(k), "disco": esterno.get(k)}
                for k in sorted(originale.keys() | esterno.keys())
                if originale.get(k) != esterno.get(k)
            }
    return report, risorse


def riferimento(risorse):
    """Stessi scale, ritagli e ordine di disegno di main.py, senza display."""
    dimensioni = {}

    def carica(nome, scala=None):
        file = f"img/{nome}.png"
        immagine = pygame.image.load(io.BytesIO(risorse[file]), file)
        dimensioni[file] = {"png": immagine.get_size(), "blit": scala or immagine.get_size()}
        return pygame.transform.scale(immagine, scala) if scala else immagine

    def pixel(superficie):
        w, h = superficie.get_size()
        rgba = pygame.image.tobytes(superficie, "RGBA")
        return np.frombuffer(rgba, dtype=np.uint8).reshape(h, w, 4)

    x, y, h, ostacoli = STATO
    sfondo = carica("sfondo", (1000, 350))
    strada = carica("street")
    moto = carica("moto2", (100, 52))
    missile = carica("obstacle", (80, 80))
    torta = carica("cake", (50, 50))
    scena = pygame.Surface((780, 400))
    scena.blit(sfondo, (0, 0))
    for a, b in ostacoli:
        scena.blit(missile, (a, b))
        scena.blit(missile, (a + 150, b + 25))
    scena.blit(moto, (x, y))
    scena.blit(strada, (h, 300))
    scena.blit(torta, (690, 320))
    # Seconda passata per separare i due fondali dagli oggetti sovrapposti.
    fondali = pygame.Surface((780, 400))
    fondali.blit(sfondo, (0, 0))
    fondali.blit(strada, (h, 300))
    return dimensioni, pixel(scena), pixel(fondali), {
        "moto": pixel(moto), "missile": pixel(missile), "torta": pixel(torta)
    }


def replica(html, canale):
    """Acquisisce il buffer del Canvas, non una schermata riscalata dal CSS."""
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel=canale)
        pagina = browser.new_page(offline=True)
        errori = []
        pagina.on("pageerror", lambda e: errori.append(str(e)))
        # F(t) disegna subito. Fermiamo solo la richiesta del prossimo fotogramma.
        pagina.add_init_script("window.requestAnimationFrame = () => 0")
        pagina.goto(html.resolve().as_uri())
        if errori:
            raise RuntimeError(errori)
        scena, fondali, oggetti = pagina.evaluate("""stato => {
            [window.x,window.y,window.h,window.O] = stato;
            F(t);
            const copia = () => j.toDataURL('image/png');
            const scena = copia(), ctx = j.getContext('2d');
            ctx.putImageData(G,0,0);
            ctx.putImageData(T,h,300);
            const fondali = copia();
            ctx.clearRect(0,0,780,400);
            B(x,y);
            M(...O[0]);
            K();
            return [scena,fondali,copia()];
        }""", STATO)
        versione = browser.version
        browser.close()

    def pixel(url):
        png = base64.b64decode(url.split(",", 1)[1])
        return np.asarray(Image.open(io.BytesIO(png)).convert("RGBA"))

    x, y, _, ((a, b),) = STATO
    oggetti = pixel(oggetti)
    return versione, pixel(scena), pixel(fondali), {
        "moto": oggetti[y:y+52, x:x+100],
        "missile": oggetti[b:b+80, a:a+80],
        "torta": oggetti[320:370, 690:740],
    }


def errore(a, b):
    """Media su tutti i canali RGB, in livelli 0..255, senza normalizzazione."""
    delta = a[..., :3].astype(float) - b[..., :3]
    return {"mae_rgb": round(float(np.abs(delta).mean()), 4),
            "rmse_rgb": round(float(np.sqrt(np.mean(delta**2))), 4)}


def confronta_sprite(a, b):
    """Separa il disaccordo geometrico da quello cromatico e dall'antialiasing."""
    m, n = a[..., 3] >= 128, b[..., 3] >= 128
    comuni, unione = m & n, m | n
    if not comuni.any():
        raise RuntimeError("Nessuna sovrapposizione nelle maschere")
    return {
        "pixel_originale": int(m.sum()),
        "pixel_replica": int(n.sum()),
        "pixel_solo_in_una_maschera": int((m ^ n).sum()),
        "iou_percento": round(100 * int(comuni.sum()) / int(unione.sum()), 4),
        "tinta_su_pixel_comuni": errore(a[comuni], b[comuni]),
        "mae_alfa_intero_sprite": round(float(np.abs(
            a[..., 3].astype(float) - b[..., 3]).mean()), 4),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zip", type=Path, default=QUI.parent / "originale" / (NOME + ".zip"))
    parser.add_argument("--cartella", type=Path, default=DISCO / NOME / NOME)
    parser.add_argument("--zip-esterno", type=Path, default=DISCO / (NOME + ".zip"))
    parser.add_argument("--senza-disco", action="store_true", help="ignora gli originali su H")
    parser.add_argument("--browser", default="msedge", help="canale Chromium di Playwright")
    parser.add_argument("--html", type=Path, default=QUI / "sviluppo.html")
    args = parser.parse_args()
    inventari, risorse = inventario(args)
    dimensioni, a, fa, originali = riferimento(risorse)
    versione, b, fb, repliche = replica(args.html, args.browser)
    if a.shape != b.shape or not np.all(b[..., 3] == 255):
        raise RuntimeError("Dimensione della scena errata o sfondo non opaco")
    report = {
        "inventario": inventari,
        "dimensioni_px": dimensioni,
        "ambiente": {"python": sys.version.split()[0], "pygame": pygame.version.ver,
                     "browser": args.browser, "versione": versione,
                     "html": args.html.name, "file": misura(args.html.read_bytes())},
        "stato_x_y_h_ostacoli_dopo_scroll": STATO,
        "metodo": ("RGB 0..255 sui pixel del Canvas. Fondali isolati senza sprite. "
                   "IoU = intersezione / unione delle maschere alfa >= 128 prima delle "
                   "occlusioni. Tinta calcolata sui soli pixel comuni alle due maschere."),
        "scena_780x400": errore(a, b),
        "sfondo_780x300": errore(fa[:300], fb[:300]),
        "strada_780x100": errore(fa[300:], fb[300:]),
        "sprite": {k: confronta_sprite(originali[k], repliche[k]) for k in originali},
    }
    OUT.mkdir(exist_ok=True)
    for nome, scena in (("originale", a), ("replica", b)):
        Image.fromarray(scena).convert("RGB").save(OUT / f"{nome}.png")
    (OUT / "risultati.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(OUT)
    print(report["scena_780x400"])
    print("IoU (%)", {k: v["iou_percento"] for k, v in report["sprite"].items()})


if __name__ == "__main__":
    main()
