"""Estrae la musica sintetizzata dal gioco e la confronta con song.mp3 (convertita in WAV mono 24 kHz).
Uso: python confronta-audio.py <originale24k.wav> <uscita.wav>"""
import sys, base64, pathlib, numpy as np, soundfile as sf, librosa
from playwright.sync_api import sync_playwright
url = (pathlib.Path(__file__).parent.parent / 'qr/payload.txt').read_text('utf8')
with sync_playwright() as p:
    b = p.chromium.launch(channel='msedge', headless=True); pg = b.new_page(); pg.goto(url); pg.wait_for_function('typeof O!="undefined"', timeout=20000)
    d = np.frombuffer(base64.b64decode(pg.evaluate('(async()=>{let u=await new Promise(k=>{let f=new FileReader;f.onload=_=>k(f.result);f.readAsDataURL(new Blob([d]))});return u.split(",")[1]})()')), np.float32).copy(); b.close()
sr = 24000; o, _ = sf.read(sys.argv[1]); n = min(len(o), len(d)); print('durate', round(len(o)/sr, 3), round(len(d)/sr, 3)); o, d = o[:n], np.clip(d[:n], -1, 1); sf.write(sys.argv[2], d, sr)
rms = lambda x: float(np.sqrt((x**2).mean())); a, z = int(4*sr), int(48*sr); print('RMS originale', round(rms(o[a:z]), 3), 'gioco', round(rms(d[a:z]), 3))
S = [np.abs(librosa.stft(x[a:z], n_fft=2048, hop_length=512)) for x in (o, d)]; f = librosa.fft_frequencies(sr=sr, n_fft=2048)
for lo, hi in ((30,60),(60,120),(120,250),(250,500),(500,1000),(1000,2000),(2000,4000),(4000,8000),(8000,12000)):
    i = (f >= lo) & (f < hi); e = [float(np.sqrt((s[i]**2).mean())) for s in S]; print(f'{lo:5d}-{hi:<5d} Hz  orig {e[0]:7.2f}  gioco {e[1]:7.2f}  diff {20*np.log10(e[1]/e[0]):+.1f} dB')
C = [librosa.feature.chroma_cqt(y=x[a:z], sr=sr, hop_length=1024, fmin=librosa.note_to_hz('C4'), n_octaves=3) for x in (o, d)]; m = min(C[0].shape[1], C[1].shape[1])
print('somiglianza melodica (chroma, coseno medio)', round(float(np.mean([np.dot(C[0][:,k], C[1][:,k]) / (np.linalg.norm(C[0][:,k])*np.linalg.norm(C[1][:,k]) + 1e-9) for k in range(m)])), 3))
E = [librosa.onset.onset_strength(y=x[a:z], sr=sr, hop_length=256) for x in (o, d)]; k = np.correlate(E[0]-E[0].mean(), E[1]-E[1].mean(), 'full'); l = (k.argmax() - len(E[1]) + 1) * 256 / sr; print('sfasamento ritmico', round(l*1000), 'ms, correlazione attacchi', round(float(k.max()/np.sqrt(((E[0]-E[0].mean())**2).sum()*((E[1]-E[1].mean())**2).sum())), 2))
