"""Textos na tela + legenda da narração (.ass/.srt) e mixagem (voz, trilha procedural, motores)."""
import os, re, json, subprocess
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
from motos import SEGMENTS, TOTAL, D

WHITE, AMBER, BLACK = '&H00FFFFFF', '&H0034B1F2', '&H00000000'


def ts(t):
    t = max(0.0, t)
    return f'{int(t // 3600)}:{int(t // 60 % 60):02d}:{t % 60:05.2f}'


def srt_ts(t):
    ms = int(round(t * 1000))
    return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


# ---------- legenda (karaokê em blocos de até 3 palavras) ----------
words = json.load(open(os.path.join(D, 'words.json')))
KEY = {'ducati', '996', '998', 'matrix', 'trinity', 'bmw', '1000', 'rr', 'cruise', 'hunt', 'marrocos', 'triumph',
       'tr6', 'trophy', 'mcqueen', 'salto', 'bud', 'ekins', 'garagem', 'créditos', 'verde', 'contramão', 'carenagem', 'chave', 'asfalto', 'reloaded', 'tom'}
groups, cur = [], []
for w in words:
    if cur and (len(cur) == 3 or w['s'] - cur[-1]['e'] > 0.35 or len(' '.join(x['w'] for x in cur + [w])) > 22):
        groups.append(cur)
        cur = []
    cur.append(w)
    if re.search(r'[.,?!:]$', w['w']):
        groups.append(cur)
        cur = []
if cur:
    groups.append(cur)

ev = []
for g in groups:
    for i, w in enumerate(g):
        en = g[i + 1]['s'] if i + 1 < len(g) else g[-1]['e'] + 0.15
        parts = []
        for j, x in enumerate(g):
            txt = x['w'].upper()
            k = re.sub(r'[^\w]', '', x['w'].lower())
            if j == i:
                parts.append(f'{{\\c{AMBER}\\fscx108\\fscy108\\t(0,90,\\fscx100\\fscy100)}}{txt}{{\\c{WHITE}}}')
            elif k in KEY:
                parts.append(f'{{\\c{AMBER}}}{txt}{{\\c{WHITE}}}')
            else:
                parts.append(txt)
        ev.append([w['s'], en, ' '.join(parts)])
ev.sort()
for k in range(len(ev) - 1):
    if ev[k + 1][0] - ev[k][1] < 0.4:
        ev[k][1] = ev[k + 1][0]

hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Anton,82,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,1,0,1,6,3,5,80,80,0,1
Style: Num,Bebas Neue,70,&H0034B1F2,&H0034B1F2,&H00000000,&H96000000,0,0,0,0,100,100,6,0,1,0,2,5,80,80,0,1
Style: Name,Anton,124,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,2,0,1,5,4,5,60,60,0,1
Style: Film,Bebas Neue,58,&H0034B1F2,&H0034B1F2,&H00000000,&H96000000,0,0,0,0,100,100,4,0,1,3,2,5,60,60,0,1
Style: Hook,Anton,112,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,2,0,1,6,4,5,60,60,0,1
Style: Tag,Anton,64,&H00000000,&H00000000,&H0034B1F2,&H00000000,0,0,0,0,100,100,1,0,3,18,0,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
L = []
CAP_Y = 1590
for s, e, txt in ev:
    L.append(f'Dialogue: 5,{ts(s)},{ts(e)},Cap,,0,0,0,,{{\\pos(540,{CAP_Y})}}{txt}')

# abertura
L.append(f'Dialogue: 6,{ts(0.15)},{ts(8.2)},Hook,,0,0,0,,{{\\pos(540,330)\\fad(150,200)\\t(0,180,\\fscx100\\fscy100)\\fscx120\\fscy120}}RECONHECE')
L.append(f'Dialogue: 6,{ts(0.35)},{ts(8.2)},Hook,,0,0,0,,{{\\pos(540,455)\\fad(150,200)\\c{AMBER}\\t(0,180,\\fscx100\\fscy100)\\fscx120\\fscy120}}ESSAS TRÊS?')

# blocos de cada moto
for seg in SEGMENTS[1:4]:
    a, b = seg['start'] + 0.15, seg['end'] - 0.1
    L.append(f'Dialogue: 6,{ts(a)},{ts(b)},Num,,0,0,0,,{{\\pos(540,240)\\fad(200,150)}}Nº {seg["num"]}')
    L.append(f'Dialogue: 6,{ts(a + 0.1)},{ts(b)},Name,,0,0,0,,{{\\pos(540,360)\\fad(120,150)\\move(540,390,540,360,0,260)}}{seg["name"]}')
    film = seg['film']
    fs = '' if len(film) < 30 else '\\fs46'
    L.append(f'Dialogue: 6,{ts(a + 0.3)},{ts(b)},Film,,0,0,0,,{{\\pos(540,470)\\fad(200,150){fs}}}{film}')

# destaque do salto
L.append(f'Dialogue: 7,{ts(75.84)},{ts(80.1)},Tag,,0,0,0,,{{\\pos(540,1370)\\fad(120,150)\\t(0,150,\\fscx100\\fscy100)\\fscx115\\fscy115}}O SALTO FOI DE BUD EKINS')

# fechamento: nome de cada moto no plano repetido + pergunta
for (a, b, n) in [(80.3, 82.9, 'DUCATI 996'), (82.9, 85.5, 'BMW S 1000 RR'), (85.5, TOTAL, 'TRIUMPH TR6 TROPHY')]:
    L.append(f'Dialogue: 6,{ts(a + 0.05)},{ts(b)},Name,,0,0,0,,{{\\pos(540,380)\\fad(100,100)\\fs110}}{n}')
L.append(f'Dialogue: 6,{ts(80.5)},{ts(TOTAL - 0.2)},Film,,0,0,0,,{{\\pos(540,250)\\fad(200,200)\\fs54}}QUAL CHAVE VOCÊ PEGAVA?')

open(os.path.join(D, 'motos.ass'), 'w').write(hdr + '\n'.join(L) + '\n')
with open(os.path.join(D, 'motos.srt'), 'w') as f:
    for n, g in enumerate(groups, 1):
        f.write(f"{n}\n{srt_ts(g[0]['s'])} --> {srt_ts(g[-1]['e'] + 0.15)}\n{' '.join(x['w'] for x in g)}\n\n")

# ---------- áudio ----------
SR = 48000
N = int(TOTAL * SR)


def ff(args):
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + args, check=True)


def load(p):
    ff(['-i', p, '-ac', '2', '-ar', str(SR), '-f', 'f32le', p + '.f32'])
    return np.fromfile(p + '.f32', np.float32).reshape(-1, 2)


rng = np.random.default_rng(1)
t = np.arange(N) / SR
BPM = 120
beat = 60 / BPM

# trilha procedural: pulso de baixo em ré menor, bumbo, chimbal, risers antes de cada bloco
mus = np.zeros(N)
roots = {0: 38, 1: 38, 2: 34, 3: 36}   # D, D, Bb, C (MIDI)
n_eighths = int(TOTAL / (beat / 2))
for k in range(n_eighths):
    st = k * beat / 2
    bar = int(st / (beat * 4))
    f0 = 440 * 2 ** ((roots[bar % 4] - 69) / 12)
    i0, n = int(st * SR), int(0.22 * SR)
    if i0 + n > N:
        break
    tt = np.arange(n) / SR
    saw = sum(np.sin(2 * np.pi * f0 * h * tt) / h for h in range(1, 7))
    mus[i0:i0 + n] += 0.22 * saw * np.exp(-tt * 9)
    if k % 2 == 0 and st > 6.4:  # bumbo nas semínimas a partir do primeiro bloco
        kick = np.sin(2 * np.pi * (50 + 90 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 14)
        mus[i0:i0 + n] += 0.9 * kick
    if k % 2 == 1 and st > 6.4:  # chimbal
        hh = sosfilt(butter(2, 7000, 'hp', fs=SR, output='sos'), rng.standard_normal(n)) * np.exp(-tt * 60)
        mus[i0:i0 + n] += 0.12 * hh
# pad sustentado
pad = sum(np.sin(2 * np.pi * 440 * 2 ** ((m - 69) / 12) * t * (1 + d)) for m in (50, 57, 62) for d in (-0.003, 0.003))
mus += 0.03 * pad * np.minimum(1, t / 3)
# riser + impacto em cada virada de bloco
for c in [8.3, 32.4, 54.1, 80.3]:
    n = int(1.2 * SR)
    i0 = int((c - 1.2) * SR)
    tt = np.arange(n) / SR
    sweep = np.sin(2 * np.pi * np.cumsum(200 + 2600 * (tt / 1.2) ** 2) / SR)
    noise = sosfilt(butter(2, [1500, 9000], 'bp', fs=SR, output='sos'), rng.standard_normal(n))
    mus[i0:i0 + n] += (0.10 * sweep + 0.12 * noise) * (tt / 1.2) ** 2
    n2 = int(1.0 * SR)
    tt2 = np.arange(n2) / SR
    boom = np.sin(2 * np.pi * (40 + 60 * np.exp(-tt2 * 8)) * tt2) * np.exp(-tt2 * 4)
    j = int(c * SR)
    mus[j:j + n2] += 1.1 * boom[:max(0, min(n2, N - j))]
ir = rng.standard_normal(int(1.2 * SR)) * np.exp(-np.arange(int(1.2 * SR)) / SR / 0.35)
mus = 0.8 * mus + 0.2 * fftconvolve(mus, ir)[:N] / 40
fade = np.minimum(1, t / 0.3) * np.minimum(1, (TOTAL - t) / 1.2).clip(0)
mus = np.stack([mus * fade] * 2, 1)
mus /= np.abs(mus).max() + 1e-9
sf.write(os.path.join(D, 'music.wav'), mus.astype(np.float32), SR)

# motores (SFX do Magnific) no início de cada bloco e no salto
sfx = np.zeros((N, 2), np.float32)
for name, at, g in [('ducati', 8.05, 0.55), ('bmw', 32.15, 0.55), ('triumph', 53.85, 0.5), ('triumph', 65.6, 0.45),
                    ('ducati', 0.1, 0.35), ('bmw', 2.9, 0.35), ('bmw', 50.3, 0.45)]:
    s = load(os.path.join(D, 'dl', f'sfx_{name}.mp3'))
    i0 = int(at * SR)
    n = min(len(s), N - i0)
    env = np.minimum(1, np.arange(n) / (0.05 * SR))[:, None] * np.minimum(1, (n - np.arange(n)) / (0.4 * SR))[:, None]
    sfx[i0:i0 + n] += s[:n] * g * env
sf.write(os.path.join(D, 'sfx.wav'), sfx, SR)

voice = load(os.path.join(D, 'dl', 'narracao.mp3'))
v = np.zeros((N, 2), np.float32)
v[:min(N, len(voice))] = voice[:N]
sf.write(os.path.join(D, 'voice_raw.wav'), v, SR)
ff(['-i', os.path.join(D, 'voice_raw.wav'), '-af', 'highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=5:release=120,loudnorm=I=-15:TP=-1.5:LRA=8', '-ar', str(SR), os.path.join(D, 'voice.wav')])
ff(['-i', os.path.join(D, 'music.wav'), '-af', 'loudnorm=I=-24:TP=-3', '-ar', str(SR), os.path.join(D, 'music_n.wav')])
ff(['-i', os.path.join(D, 'voice.wav'), '-i', os.path.join(D, 'music_n.wav'), '-i', os.path.join(D, 'sfx.wav'),
    '-filter_complex', '[0]asplit=2[v][sc];[1][sc]sidechaincompress=threshold=0.04:ratio=5:attack=30:release=300[m];'
    f'[v][m][2]amix=inputs=3:normalize=0,alimiter=limit=0.9,afade=t=out:st={TOTAL - 0.6}:d=0.6[a]',
    '-map', '[a]', '-ar', str(SR), os.path.join(D, 'mix.wav')])
print('ok', len(ev), 'eventos de legenda')
