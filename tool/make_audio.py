"""Synthesises every sound in assets/audio from scratch. Run: python tool/make_audio.py (needs numpy)"""
import os, wave
import numpy as np

SR = 22050
OUT = os.path.join(os.path.dirname(__file__), '..', 'assets/audio')
R = np.random.default_rng(7)


def t(d): return np.arange(int(SR*d))/SR
def noise(d, lo, hi, tilt=0.0):
    """Band-limited noise built in the frequency domain, so it loops without a seam."""
    n = int(SR*d); f = np.fft.rfftfreq(n, 1/SR)
    g = 1/(1+(lo/np.maximum(f, 1))**6)/(1+(f/hi)**6)*np.maximum(f, 20)**tilt
    x = np.fft.irfft(g*np.exp(1j*R.uniform(0, 2*np.pi, len(f))), n); return x/np.abs(x).max()
def lfo(d, k, lo, p=0): return lo+(1-lo)*(.5+.5*np.sin(2*np.pi*k*t(d)/d+p))      # k whole cycles per loop
def ticks(d, n, f0, f1, decay):
    x = np.zeros(int(SR*d))
    for i in R.integers(0, len(x), n):
        L = int(SR*decay*5); q = np.arange(L)/SR; g = np.sin(2*np.pi*R.uniform(f0, f1)*q)*np.exp(-q/decay)*R.uniform(.2, 1)
        x[(i+np.arange(L)) % len(x)] += g
    return x/np.abs(x).max()
def fade(x, a=.004, b=.03):
    n, m = int(SR*a), int(SR*b); x = x.copy(); x[:n] *= np.linspace(0, 1, n); x[-m:] *= np.linspace(1, 0, m); return x
def tone(f, d, dec, h=(1, .35, .12)): q = t(d); return sum(a*np.sin(2*np.pi*f*(i+1)*q)*np.exp(-q/dec*(1+i*.7)) for i, a in enumerate(h))
def mixat(d, parts):
    x = np.zeros(int(SR*d))
    for at, p in parts: i = int(at*SR); n = min(len(p), len(x)-i); x[i:i+n] += p[:n]
    return x
def save(name, x, peak=.7):
    x = x/np.abs(x).max()*peak
    with wave.open(os.path.join(OUT, name+'.wav'), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes())


os.makedirs(OUT, exist_ok=True)
D = 2.0
loops = dict(
    foam=.5*noise(D, 500, 3800)*lfo(D, 5, .5)+.55*ticks(D, 420, 1400, 5200, .003),
    spray=noise(D, 1500, 8500, .1)*lfo(D, 9, .85), steam=noise(D, 700, 5200)*lfo(D, 2, .7),
    scrub=noise(D, 1200, 6500)*lfo(D, 8, .12)+.3*ticks(D, 320, 2500, 6500, .0015),
    cream=noise(D, 220, 1700)*lfo(D, 4, .35)+.25*ticks(D, 60, 500, 1300, .01),
    swab=noise(D, 700, 3600)*lfo(D, 6, .2), scrape=noise(D, 2200, 7600)*lfo(D, 11, .1)+.4*ticks(D, 200, 3000, 6000, .002),
    brush=noise(D, 1600, 7000)*lfo(D, 14, .05), hum=.6*np.sin(2*np.pi*196*t(D))*lfo(D, 4, .7)+.3*np.sin(2*np.pi*294*t(D))+.08*noise(D, 300, 2000),
    peel=noise(D, 900, 5200)*lfo(D, 7, .35)+.6*ticks(D, 260, 900, 3600, .003))
for k, x in loops.items(): save(k, x, .5)
q = t(.22); save('pop', fade(np.sin(2*np.pi*(260*q+900*q*q*2))*np.exp(-q/.035)+.35*noise(.22, 800, 5000)*np.exp(-q/.012)))
q = t(.2); save('pluck', fade(np.sin(2*np.pi*(1150*q-1500*q*q))*np.exp(-q/.028)+.3*noise(.2, 2500, 8000)*np.exp(-q/.006)))
q = t(.24); c1 = noise(.24, 2500, 9000); save('clip', fade(c1*np.exp(-q/.006)+np.where(q > .05, c1*np.exp(-np.maximum(q-.05, 0)/.01), 0)*.9+.4*tone(2100, .24, .03)))
save('click', fade(tone(1500, .16, .02)+.3*tone(2900, .16, .012)))
save('tap', fade(tone(620, .1, .018, (1, .2))), .45)
save('bonus', fade(mixat(.9, [(i*.06, tone(f, .8, .18)) for i, f in enumerate((1319, 1568, 2093, 2637))]), b=.2), .5)
save('chime', fade(mixat(1.6, [(0, tone(659, 1.5, .45)), (.11, tone(988, 1.4, .5)), (.22, tone(1319, 1.3, .55))]), b=.4), .55)
save('coin', fade(mixat(.6, [(0, tone(1568, .5, .09)), (.07, tone(2093, .5, .16))]), b=.1), .45)
save('reveal', fade(mixat(3.0, [(i*.09, tone(f, 2.4, .7)) for i, f in enumerate((392, 494, 587, 784, 988, 1175, 1568))]), b=.8), .6)
# 32 s pad and soft bells; every voice is wrapped round the end so the loop is seamless
L = 32.0; m = np.zeros(int(SR*L))
def add(at, x): m[(int(at*SR)+np.arange(len(x))) % len(m)] += x
for i, ch in enumerate([(147, 220, 277, 330), (123, 185, 247, 294), (98, 196, 247, 370), (110, 220, 277, 330)]*1):
    q = t(10.0); env = np.clip(q/2.2, 0, 1)*np.clip((10-q)/2.2, 0, 1)
    for f in ch:
        for det in (-.6, .6): add(i*8, .10*env*(np.sin(2*np.pi*(f+det)*q)+.25*np.sin(4*np.pi*(f+det)*q)))
    for k, st in enumerate((0, 1.5, 3, 5, 6.5)): add(i*8+st, .13*tone(ch[(k*2+i) % 4]*4 if k % 2 else ch[(k+1) % 4]*2, 3.0, .8, (1, .2, .05)))
save('music', m, .5)
print(sorted(os.listdir(OUT)))
