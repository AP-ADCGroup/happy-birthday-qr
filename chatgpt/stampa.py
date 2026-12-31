"""Crea l'A4 vettoriale e verifica il QR sulla pagina intera a 300 dpi.

    python stampa.py             crea e collauda output/pdf/HappyBirthday.pdf
    python stampa.py --verifica  collauda la copia su disco senza rigenerarla

Servono il PNG generato da qr.py e il fotogramma confronto/replica.png.
I soli caratteri esterni usati per il foglio sono inclusi in ReportLab.
"""
import argparse
import hashlib
import re
from pathlib import Path

import numpy as np
import pypdfium2 as pdfium
import reportlab
import zxingcpp
from PIL import Image
from pypdf import PdfReader
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

QUI = Path(__file__).resolve().parent
PDF = QUI / "output" / "pdf" / "HappyBirthday.pdf"
TITOLO = "Happy Birthday<3"
LARGHEZZA, ALTEZZA = A4
LATO = 160.02 * 72 / 25.4
SINISTRA = (LARGHEZZA - LATO) / 2
BLU = HexColor("#19213F")
ROSA = HexColor("#CF2270")
VIOLA = HexColor("#5A469A")

# Lettere del titolo disegnate su una griglia. Un numero per riga,
# con il bit più significativo a sinistra. Due righe per i discendenti.
LETTERE = {
    "H": (17,17,17,31,17,17,17),
    "a": (0,0,14,1,15,17,15),
    "p": (0,0,30,17,17,17,30,16,16),
    "y": (0,0,17,17,17,17,15,1,14),
    " ": (),
    "B": (30,17,17,30,17,17,30),
    "i": (2,0,6,2,2,2,7),
    "r": (0,0,22,25,16,16,16),
    "t": (8,8,30,8,8,9,6),
    "h": (16,16,30,17,17,17,17),
    "d": (1,1,15,17,17,17,15),
    "<": (1,2,4,8,4,2,1),
    "3": (30,1,1,14,1,1,30),
    "2": (14,17,1,2,4,8,31),
    "0": (14,17,19,21,25,17,14),
}


def pixel(c, testo, x, alto, passo, colore):
    """Titolo vettoriale. Conserviamo il testo anche come ActualText PDF."""
    c.addLiteral("/Span << /ActualText <" + testo.encode("ascii").hex() + "> >> BDC")
    for carattere in testo:
        c.setFillColor(ROSA if carattere in "<3" else colore)
        colonne = 3 if carattere in "i " else 4 if carattere == "<" else 5
        forma = c.beginPath()
        for riga, bits in enumerate(LETTERE[carattere]):
            for col in range(colonne):
                if bits & 1 << (colonne-col-1):
                    forma.rect(x+col*passo, ALTEZZA-alto-(riga+1)*passo, passo, passo)
        if carattere != " ":
            c.drawPath(forma, stroke=0, fill=1)
        x += (colonne + 1.35) * passo
    c.addLiteral("EMC")


def simbolo(c, alto):
    """Trascrive le righe del PNG in tracciati neri, inclusi i margini bianchi."""
    with Image.open(QUI / "HappyBirthday.png") as immagine:
        png = np.array(immagine.convert("L"))
    n = 189
    blocchi = png.reshape(n, 20, n, 20)
    mappa = blocchi[:, 0, :, 0]
    if not np.all(blocchi == mappa[:, None, :, None]) or not np.isin(mappa, [0, 255]).all():
        raise ValueError("Il PNG non ha moduli uniformi da 20 pixel.")
    if not (mappa[:6].all() and mappa[-6:].all() and mappa[:, :6].all() and mappa[:, -6:].all()):
        raise ValueError("Manca il margine di sei moduli bianchi.")
    c.saveState()
    c.translate(SINISTRA, ALTEZZA-alto-LATO)
    c.scale(LATO/n, LATO/n)
    c.setFillGray(0)
    # Un solo tracciato per evitare sottili giunzioni fra moduli adiacenti.
    forma = c.beginPath()
    for y, riga in enumerate(mappa):
        linea = "".join("0" if valore else "1" for valore in riga)
        for tratto in re.finditer("1+", linea):
            forma.rect(tratto.start(), n-y-1, tratto.end()-tratto.start(), 1)
    c.drawPath(forma, stroke=0, fill=1)
    c.restoreState()


def crea():
    PDF.parent.mkdir(exist_ok=True, parents=True)
    font = Path(reportlab.__file__).parent / "fonts"
    pdfmetrics.registerFont(TTFont("Vera", str(font / "Vera.ttf")))
    pdfmetrics.registerFont(TTFont("VeraBd", str(font / "VeraBd.ttf")))
    c = Canvas(str(PDF), pagesize=A4, invariant=1, pageCompression=1)
    c.setTitle(TITOLO)
    c.setAuthor("")
    c.setSubject("2022")
    pixel(c, TITOLO, SINISTRA, 31, 3.80, BLU)
    pixel(c, "2022", SINISTRA + LATO - 24.05*2.15, 41, 2.15, VIOLA)

    # Una fascia del fotogramma di confronto, con moto, due sagome e torta.
    with Image.open(QUI / "confronto" / "replica.png") as scena:
        fascia = scena.crop((0, 146, 780, 385))
        altezza = LATO * fascia.height / fascia.width
        c.drawImage(ImageReader(fascia), SINISTRA, ALTEZZA-80-altezza, LATO, altezza)
    simbolo(c, 226)

    def istruzioni(alto, etichetta, righe):
        c.setFillColor(VIOLA)
        c.setFont("VeraBd", 10.4)
        c.drawString(SINISTRA, ALTEZZA-alto, etichetta)
        c.setFillColor(BLU)
        c.setFont("Vera", 10.4)
        for i, frase in enumerate(righe):
            if c.stringWidth(frase, "Vera", 10.4) > LATO - 88:
                raise ValueError(f"Riga troppo lunga: {frase}")
            c.drawString(SINISTRA+88, ALTEZZA-alto-13*i, frase)

    istruzioni(694, "Android", [
        "Scansiona il QR e copia tutto il testo. In Firefox o Edge,",
        "incollalo nella barra degli indirizzi e premi Vai. Evita Chrome.",
    ])
    istruzioni(725, "iPhone", [
        "In Comandi Rapidi tocca + e aggiungi le tre azioni in ordine.",
        "1. Scansiona un codice a barre o QR",
        "2. URL con il solo risultato della scansione, senza https://",
        "3. Apri URL. Salva il comando, avvialo e inquadra il QR.",
    ])
    istruzioni(782, "Guida", [
        "Trascina per guidare e solleva il dito per avviare la musica.",
        "Se la moto si ferma sotto la strada, tocca per ripartire.",
    ])
    istruzioni(813, "Tastiera", ["Usa le frecce per guidare e la barra spaziatrice per ripartire."])
    c.showPage()
    c.save()


def verifica():
    pdf = PdfReader(PDF)
    if len(pdf.pages) != 1 or pdf.metadata.title != TITOLO:
        raise ValueError("Numero di pagine o titolo errato.")
    pagina = pdf.pages[0]
    if not np.allclose([pagina.mediabox.width, pagina.mediabox.height], A4, atol=0.01):
        raise ValueError("Formato diverso da A4.")
    testo = pagina.extract_text()
    posizione = 0
    for frase in [
        "Android", "Scansiona il QR e copia tutto il testo", "Firefox o Edge",
        "incollalo nella barra degli indirizzi e premi Vai", "Evita Chrome",
        "iPhone", "Comandi Rapidi", "1. Scansiona un codice a barre o QR",
        "2. URL con il solo risultato della scansione", "3. Apri URL",
        "Salva il comando", "Guida", "avviare la musica", "tocca per ripartire", "Tastiera",
    ]:
        indice = testo.find(frase, posizione)
        if indice < 0:
            raise ValueError(f"Testo assente o fuori ordine nel PDF: {frase}")
        posizione = indice + len(frase)
    with pdfium.PdfDocument(PDF) as documento:
        bitmap = documento[0].render(scale=300/72)
        immagine = bitmap.to_pil().convert("L")
        codici = zxingcpp.read_barcodes(immagine, formats=zxingcpp.BarcodeFormat.QRCode)
    if len(codici) != 1 or codici[0].bytes != (QUI / "payload.txt").read_bytes():
        raise ValueError("La pagina intera non restituisce il payload esatto.")
    print(PDF)
    print(f"PDFium 300 dpi, {immagine.size}, un QR, {len(codici[0].bytes)} byte identici.")
    print("SHA-256 PDF", hashlib.sha256(PDF.read_bytes()).hexdigest())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("--verifica", action="store_true")
    if not parser.parse_args().verifica:
        crea()
    verifica()
