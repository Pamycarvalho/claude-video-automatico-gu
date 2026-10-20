"""Áudio: monta a voz conforme a EDL, trata (HPF, denoise, compressor, -16 LUFS), gera trilha
original (piano + cordas + vinil, clima Lana) e SFX de projetor/película. Duas mixagens."""
import sys, os, subprocess
import numpy as np, soundfile as sf
from scipy.signal import fftconvolve, butter, sosfilt
from edl import build_shots

SRC = sys.argv[1]
W = os.path.dirname(os.path.abspath(__file__))
SR = 48000
SHOTS = build_shots()
TOTAL = SHOTS[-1]['out'][1]
N = int(round(TOTAL * SR))


def ff(args):
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + args, check=True)


# ---------- voz ----------
ff(['-i', SRC, '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', os.path.join(W, 'src48.f32')])
src = np.fromfile(os.path.join(W, 'src48.f32'), np.float32).reshape(-1, 2)
voice = np.zeros((N, 2), np.float32)
XF = int(0.012 * SR)
for s in SHOTS:
    a, b = int(s['src'][0] * SR), int(s['src'][1] * SR)
    o = int(round(s['out'][0] * SR))
    seg = src[a:b].copy()
    ramp = np.linspace(0, 1, XF, dtype=np.float32)[:, None]
    seg[:XF] *= ramp
    seg[-XF:] *= ramp[::-1]
    n = min(len(seg), N - o)
    voice[o:o + n] += seg[:n]
sf.write(os.path.join(W, 'voice_raw.wav'), voice, SR)
ff(['-i', os.path.join(W, 'voice_raw.wav'), '-af',
    'highpass=f=80,afftdn=nf=-32:nr=10,'
    'acompressor=threshold=-18dB:ratio=3:attack=8:release=160:makeup=2,'
    'loudnorm=I=-16:TP=-1.5:LRA=9,aresample=48000',
    '-ar', str(SR), os.path.join(W, 'voice.wav')])


# ---------- trilha original ----------
def note(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def piano(f, dur, vel=0.5):
    t = np.arange(int(dur * SR)) / SR
    y = np.zeros_like(t)
    for k, amp in enumerate([1, 0.45, 0.22, 0.12, 0.06, 0.03], 1):
        y += amp * np.sin(2 * np.pi * f * k * 1.0007 ** (k - 1) * t) * np.exp(-t * (1.6 + 0.9 * k))
    y *= np.minimum(1, t / 0.004)
    return vel * y


def strings(freqs, dur):
    t = np.arange(int(dur * SR)) / SR
    y = np.zeros_like(t)
    vib = 1 + 0.0025 * np.sin(2 * np.pi * 5.2 * t)
    for f in freqs:
        for det in (-0.004, 0.0, 0.005):
            for k in range(1, 7):
                y += np.sin(2 * np.pi * f * (1 + det) * k * np.cumsum(vib) / SR) / k ** 1.3
    env = np.minimum(1, t / 1.4) * np.minimum(1, (dur - t) / 1.2).clip(0)
    return y * env / (len(freqs) * 3 * 2.2)


BPM = 64
BEAT = 60 / BPM
BAR = BEAT * 4
# Am  Fmaj7  C  G/B  (lento, melancólico)
PROG = [([57, 60, 64, 69], 45), ([53, 57, 60, 64], 41), ([48, 52, 55, 60], 48), ([47, 50, 55, 59], 43)]
music = np.zeros(N + SR * 4)
bar = 0
while bar * BAR < TOTAL + 2:
    chord, bass = PROG[bar % 4]
    o = int(bar * BAR * SR)
    st = strings([note(m) for m in chord[:3]], BAR + 1.5)
    music[o:o + len(st)] += 0.55 * st[:len(music) - o]
    b = piano(note(bass - 12), BAR, 0.55)
    music[o:o + len(b)] += b[:len(music) - o]
    arp = [chord[0], chord[1], chord[2], chord[3] + 12, chord[2], chord[1] + 12, chord[3], chord[2]]
    for j, m in enumerate(arp):
        oo = o + int(j * BEAT / 2 * SR)
        p = piano(note(m + 12), 2.2, 0.20 if j % 2 else 0.26)
        music[oo:oo + len(p)] += p[:len(music) - oo]
    bar += 1
music = music[:N]
# "fita": filtro passa-baixa e leve wow
sos = butter(2, 5200, 'lp', fs=SR, output='sos')
music = sosfilt(sos, music)
# reverb (IR de ruído com decaimento) estéreo
rr = np.random.default_rng(7)
irl = rr.standard_normal(int(2.6 * SR)) * np.exp(-np.arange(int(2.6 * SR)) / SR / 0.75)
irr = rr.standard_normal(int(2.6 * SR)) * np.exp(-np.arange(int(2.6 * SR)) / SR / 0.75)
L = 0.7 * music + 0.3 * fftconvolve(music, irl)[:N] / 25
R = 0.7 * music + 0.3 * fftconvolve(music, irr)[:N] / 25
mus = np.stack([L, R], 1)
# vinil: chiado + estalos
hiss = sosfilt(butter(2, [800, 6000], 'bp', fs=SR, output='sos'), rr.standard_normal(N)) * 0.004
cr = np.zeros(N)
pos = rr.integers(0, N, int(TOTAL * 9))
cr[pos] = rr.uniform(0.05, 0.35, len(pos)) * rr.choice([-1, 1], len(pos))
cr = sosfilt(butter(2, 1500, 'hp', fs=SR, output='sos'), cr)
mus += (hiss + cr * 0.6)[:, None]
fade = np.ones(N)
fi, fo = int(1.2 * SR), int(2.0 * SR)
fade[:fi] = np.linspace(0, 1, fi)
fade[-fo:] = np.linspace(1, 0, fo)
mus *= fade[:, None]
mus /= np.abs(mus).max() + 1e-9
sf.write(os.path.join(W, 'music_raw.wav'), mus.astype(np.float32), SR)
ff(['-i', os.path.join(W, 'music_raw.wav'), '-af', 'loudnorm=I=-22:TP=-3:LRA=7',
    '-ar', str(SR), os.path.join(W, 'music.wav')])

# ---------- SFX (procedurais) ----------
sfx = np.zeros((N, 2))
r2 = np.random.default_rng(3)


def projector(dur, gain):
    t = np.arange(int(dur * SR)) / SR
    clicks = (np.sin(2 * np.pi * 24 * t) > 0.92).astype(float)
    clicks = sosfilt(butter(2, [900, 4000], 'bp', fs=SR, output='sos'), clicks + 0.05 * r2.standard_normal(len(t)))
    motor = sosfilt(butter(2, [90, 300], 'bp', fs=SR, output='sos'), r2.standard_normal(len(t))) * 0.25
    env = np.minimum(1, t / 0.25) * np.minimum(1, (dur - t) / 0.6).clip(0)
    return (clicks + motor) * env * gain


def swell(dur, gain):
    n = int(dur * SR)
    t = np.arange(n) / SR
    noise = r2.standard_normal(n)
    out = np.zeros(n)
    for k in range(0, n, 2400):  # passa-banda varrendo pra cima (sopro de luz)
        fc = 300 + 3500 * (k / n)
        sos = butter(2, [fc * 0.7, fc * 1.4], 'bp', fs=SR, output='sos')
        out[k:k + 2400] = sosfilt(sos, noise[k:k + 2400])
    env = np.sin(np.pi * t / dur) ** 2
    return out * env * gain


def place(sig, t0):
    o = int(t0 * SR)
    n = min(len(sig), N - o)
    sfx[o:o + n] += sig[:n, None]


cut1 = SHOTS[1]['out'][0]
place(projector(1.4, 0.10), cut1 - 0.55)
place(swell(0.6, 0.20), cut1 - 0.35)
for s in SHOTS:
    if s['tag'] == 'push' and s['src'][0] > 26:
        place(swell(0.5, 0.12), s['out'][0] - 0.28)
        break
place(projector(1.8, 0.09), TOTAL - 1.9)
sfx = sfx / (np.abs(sfx).max() + 1e-9) * 0.25  # ~ -12 dBFS pico
sf.write(os.path.join(W, 'sfx.wav'), sfx.astype(np.float32), SR)

# ---------- mixagens ----------
fades = f'afade=t=in:d=0.3,afade=t=out:st={TOTAL - 0.3:.3f}:d=0.3'
ff(['-i', os.path.join(W, 'voice.wav'), '-i', os.path.join(W, 'sfx.wav'), '-filter_complex',
    f'[0][1]amix=inputs=2:normalize=0,alimiter=limit=0.89,{fades}[a]', '-map', '[a]',
    '-ar', str(SR), os.path.join(W, 'mix_sem_trilha.wav')])
ff(['-i', os.path.join(W, 'voice.wav'), '-i', os.path.join(W, 'music.wav'), '-i', os.path.join(W, 'sfx.wav'),
    '-filter_complex',
    '[0]asplit=2[v][sc];'
    '[1][sc]sidechaincompress=threshold=0.03:ratio=4:attack=60:release=450:makeup=1[m];'
    f'[v][m][2]amix=inputs=3:normalize=0,alimiter=limit=0.89,{fades}[a]',
    '-map', '[a]', '-ar', str(SR), os.path.join(W, 'mix_com_trilha.wav')])
print('audio ok', TOTAL)
