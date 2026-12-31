"""Quanti passi al secondo fa main.py del 2022, con orologio vero e finestra nascosta. Lo avvia prestazioni.py; basta pygame.
Uso: python stress/velocita.py CARTELLA_DEL_GIOCO preciso|normale
preciso: Windows 11 rispetta il timer da 1 ms chiesto dal gioco, come fa di solito per una finestra in primo piano.
normale: Windows lo ignora, come puo' fare per una finestra nascosta, e ogni attesa si allunga."""
import ctypes, json, os, statistics, sys, time, types
os.environ.update(SDL_AUDIODRIVER='dummy', PYGAME_HIDE_SUPPORT_PROMPT='1')
if sys.platform == 'win32':
    class Stato(ctypes.Structure): _fields_ = [(k, ctypes.c_ulong) for k in ('versione', 'quali', 'stato')]
    k = ctypes.windll.kernel32; k.GetCurrentProcess.restype = ctypes.c_void_p; s = Stato(1, 4, 0 if sys.argv[2] == 'preciso' else 4); k.SetProcessInformation(ctypes.c_void_p(k.GetCurrentProcess()), 4, ctypes.byref(s), ctypes.sizeof(s))
import pygame
passi, attese, vera, tasti, Clock = [], [], pygame.display.set_mode, pygame.key.get_pressed, pygame.time.Clock
def conta():
    passi.append(time.perf_counter())
    if passi[-1] - passi[0] > 4: raise SystemExit
    return tasti()
class Orologio:
    def __init__(s): s.vero = Clock()
    def tick(s, f): t = time.perf_counter(); s.vero.tick(f); attese.append(time.perf_counter() - t)
pygame.display.set_mode, pygame.key.get_pressed, pygame.time.Clock = lambda d: vera(d, pygame.HIDDEN), conta, Orologio
sys.modules['pkg_resources'] = types.SimpleNamespace(working_set=[types.SimpleNamespace(key='pygame==2.1.2')]); os.chdir(sys.argv[1])
try: exec(compile(open('main.py', encoding='utf8').read(), 'main.py', 'exec'), {'__name__': '__main__'})
except SystemExit: pass
d = [b - a for a, b in zip(passi, passi[1:])]; m = lambda v: round(statistics.median(v) * 1000, 2)
print(json.dumps(dict(pygame=pygame.version.ver, timer=sys.argv[2], passi_al_secondo=round(len(d) / (passi[-1] - passi[0]), 1), lavoro_ms=m([a - b for a, b in zip(d, attese)]), attesa_di_tick_ms=m(attese))))
