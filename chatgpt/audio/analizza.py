"""Ricava la tabella del loop dal solo MP3 dell'utente e verifica musica.js.

Uso: python analizza.py [percorso/HappyBirthday^3^.zip | percorso/song.mp3]
L'archivio viene aperto solo in lettura. Non si esegue il codice del backup.
"""
import csv
import hashlib
import math
import re
import sys
import zipfile
from pathlib import Path

import miniaudio
import numpy as np


HERE = Path(__file__).resolve().parent
SHA = "3fdc4d63fe05feced9fc27aa817e56279291767b06c94bde5eab46879eb19bea"
RATE = 16000
# Scelta manuale dopo ascolto e ispezione dello spettro. Ogni lettera indica
# il rango per ampiezza del picco scelto (A = primo, B = secondo, ecc.).
# I ranghi non contengono le frequenze e non sono necessari in esecuzione.
PICKS = (
    "ABBDBBBCBBBCABAB"
    "ADBCABDCACACCBBB"
    "BBCCBCCBBCBDACDC"
    "AEDDBBFBACCDBBAC"
)


def original(path):
    if path.suffix.lower() == ".zip":
        with zipfile.ZipFile(path, "r") as z:
            data = z.read("HappyBirthday^3^/song.mp3")
    else:
        data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != SHA:
        raise ValueError("Il file audio differisce dal backup usato per il QR.")
    info = miniaudio.mp3_get_info(data)
    print(f"{len(data)} B, {info.nchannels} canali, {info.sample_rate} Hz, "
          f"{info.num_frames} frame, {info.duration:.6f} s")
    decoded = miniaudio.decode(data, output_format=miniaudio.SampleFormat.FLOAT32,
                               nchannels=1, sample_rate=RATE)
    return np.array(decoded.samples)


def beat(x):
    """Stima il tempo con flusso spettrale e fit lineare dei 64 attacchi."""
    hop, win = 80, 1024
    windows = np.lib.stride_tricks.sliding_window_view(x[:RATE * 20], win)[::hop]
    magnitudes = np.abs(np.fft.rfft(windows * np.hanning(win).astype('f'), axis=1))
    flux = np.maximum(0, np.diff(magnitudes, axis=0)).sum(axis=1)
    times = (np.arange(len(flux)) * hop + (win + hop) / 2) / RATE
    pattern = flux[:3600]
    acf = np.correlate(pattern, pattern, mode="full")[len(pattern)-1:]
    # Dopo ascolto, ricerca della pulsazione di due quarti tra 0,875 e 1,050 s.
    step = (175 + np.argmax(acf[175:211])) * hop / RATE / 4
    first = times[np.argmax(flux[:130])]
    hits = []
    for i in range(64):
        # La prima nota acuta entra dopo 14 ottavi di percussioni.
        center = first + (i + 14) * step
        indices = np.flatnonzero(abs(times - center) < 0.055)
        hits.append(times[indices[flux[indices].argmax()]])
    slope, intercept = np.polyfit(np.arange(64), hits, 1)
    err = np.std(hits - intercept - slope * np.arange(64))
    print(f"Entrata {intercept:.6f} s, {30/slope:.3f} BPM, "
          f"scarto temporale RMS {1000 * err:.2f} ms")
    if round(30 / slope) != 126:
        raise ValueError("La pulsazione misurata non corrisponde al loop.")
    return 30 / round(30 / slope)


def spectral_peaks(samples):
    """Massimi locali da circa 40 Hz a 4 kHz in ordine di ampiezza."""
    size = 16384
    spectrum = np.abs(np.fft.rfft(np.hanning(len(samples)) * samples, size))[:size//4]
    peaks = np.flatnonzero((spectrum[1:-1] >= spectrum[:-2]) &
                           (spectrum[1:-1] > spectrum[2:])) + 1
    peaks = peaks[peaks > 40]
    return peaks[np.argsort(-spectrum[peaks])] * RATE / size


def extract(x, step):
    notes = []
    rows = []
    for i, choice in enumerate(PICKS):
        t = 3.831 + i * step
        segment = x[round(t * RATE):round((t + 0.200) * RATE)]
        rank = ord(choice) - ord("A")
        hz = spectral_peaks(segment)[rank]
        number = 69 + 12 * math.log2(hz / 440)
        note = round(number)
        notes.append(chr(note + 5))
        kind = "melodia" if note > 60 else "colpo" if note == 37 else "basso"
        rows.append((i, f"{t:.6f}", kind, rank + 1, f"{hz:.3f}", f"{number:.3f}",
                     note, notes[-1], f"{.004581*2**((note+5)/12)*8400/math.tau:.3f}"))
    return "".join(notes), rows


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent.parent / "originale" / "HappyBirthday^3^.zip"
    x = original(path)
    notes, rows = extract(x, beat(x))
    script = (HERE / "musica.js").read_text(encoding="ascii")
    data = re.search(r"'([^']+)'.charCodeAt", script).group(1)
    if notes != data or len(notes) != 64:
        raise ValueError(f"Tabella diversa dallo script. Misura ottenuta: {notes}")
    with (HERE / "misure.csv").open("w", encoding="ascii", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(("ottavo", "posizione_s", "parte", "rango", "picco_Hz",
                         "midi_misurato", "midi", "carattere", "sintesi_Hz"))
        writer.writerows(rows)
    print(f"Tabella verificata, {len(notes)}/64 valori. Dettagli in misure.csv")


if __name__ == "__main__":
    main()
