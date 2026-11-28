"""Reels '3 motos que roubaram a cena no cinema'.
Uso: python3 motos.py [saida.mp4]
Cenas dos filmes (opcional) em clips/: ducati.mp4, bmw.mp4, triumph.mp4.
Sem o arquivo, o trecho vira um quadro de marcação dizendo qual cena entra ali."""
import os, sys, json, math, subprocess
import numpy as np, cv2

D = os.path.dirname(os.path.abspath(__file__))
FPS, W, H = 30, 1080, 1920
TOTAL = 52.6
AMBER = (0xF2, 0xB1, 0x34)

# ---------- linha do tempo (segundos da narração) ----------
SEGMENTS = [
    dict(key='abertura', start=0.0, end=6.6),
    dict(key='ducati', start=6.6, end=20.2, num='01', name='DUCATI 996', film='MATRIX RELOADED • 2003',
         scene='Trinity na Ducati, desvios no trânsito, close na carenagem'),
    dict(key='bmw', start=20.2, end=33.8, num='02', name='BMW S 1000 RR', film='MISSÃO: IMPOSSÍVEL – NAÇÃO SECRETA • 2015',
         scene='Cruise identificado, moto inclinando na curva, aceleração'),
    dict(key='triumph', start=33.8, end=46.4, num='03', name='TRIUMPH TR6 TROPHY', film='FUGINDO DO INFERNO • 1963',
         scene='Perseguição no campo, plano aberto do salto, aterrissagem'),
    dict(key='fechamento', start=46.4, end=TOTAL),
]

# Planos: (moto, tempo_inicio_saida, tempo_fim_saida, ponto_de_entrada_no_clipe, zoom)
# Os pontos de entrada são ajustados quando as cenas reais chegarem (CLIP_IN abaixo).
CLIP_IN = json.load(open(os.path.join(D, 'clip_in.json'))) if os.path.exists(os.path.join(D, 'clip_in.json')) else {}


def plan():
    shots = []
    # abertura: três cortes rápidos antecipando cada moto
    t = 0.0
    for k, (m, dur) in enumerate([('ducati', 2.0), ('bmw', 2.0), ('triumph', 2.6)]):
        shots.append((m, t, t + dur, CLIP_IN.get(f'{m}_teaser', 0.0), 1.15))
        t += dur
    # blocos de cada moto: cortes a cada ~2,2s (mais rápidos na aceleração da BMW)
    for seg in SEGMENTS[1:4]:
        m = seg['key']
        cut = 1.7 if m == 'bmw' else 2.3
        t, i, src = seg['start'], 0, CLIP_IN.get(m, 0.0)
        while t < seg['end'] - 0.05:
            e = min(t + cut, seg['end'])
            shots.append((m, t, e, src, 1.0 + 0.08 * (i % 2)))
            src += e - t
            t, i = e, i + 1
    # fechamento: um plano de cada, na mesma ordem
    t = 46.4
    for m, dur in [('ducati', 2.0), ('bmw', 2.0), ('triumph', TOTAL - 50.4)]:
        shots.append((m, t, t + dur, CLIP_IN.get(f'{m}_final', 0.0), 1.1))
        t += dur
    return shots


SHOTS = plan()
CUTS = sorted({round(s[1], 3) for s in SHOTS})


# ---------- fontes de imagem ----------
class Clip:
    def __init__(self, m):
        self.path = os.path.join(D, 'clips', f'{m}.mp4')
        self.cap = cv2.VideoCapture(self.path) if os.path.exists(self.path) else None
        self.fps = self.cap.get(cv2.CAP_PROP_FPS) if self.cap else FPS

    def frame(self, t):
        if not self.cap:
            return None
        self.cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
        ok, f = self.cap.read()
        return cv2.cvtColor(f, cv2.COLOR_BGR2RGB) if ok else None


CLIPS = {}
PANEL_W, PANEL_H, PANEL_Y = 1080, 860, 560

SCENES = {s['key']: s for s in SEGMENTS if 'scene' in s}


def placeholder(m, t):
    """Quadro de marcação: indica qual cena do filme entra aqui."""
    img = np.zeros((PANEL_H, PANEL_W, 3), np.uint8)
    g = np.linspace(28, 10, PANEL_H, dtype=np.float32)[:, None, None]
    img[:] = np.clip(g * np.array([1.0, 0.9, 0.8]), 0, 255).astype(np.uint8)
    # faixa de "luz de farol" animada
    x = int((t * 420) % (PANEL_W + 600)) - 300
    cv2.ellipse(img, (x, PANEL_H // 2), (260, 60), 0, 0, 360, (60, 52, 38), -1)
    img = cv2.GaussianBlur(img, (0, 0), 25)
    cv2.rectangle(img, (40, 40), (PANEL_W - 40, PANEL_H - 40), (90, 80, 60), 2)
    s = SCENES[m]
    cv2.putText(img, 'CENA DO FILME AQUI', (90, PANEL_H // 2 - 30), cv2.FONT_HERSHEY_DUPLEX, 1.6, AMBER, 2, cv2.LINE_AA)
    words, line, y = s['scene'].split(), '', PANEL_H // 2 + 40
    for w_ in words:
        if len(line + ' ' + w_) > 34:
            cv2.putText(img, line, (90, y), cv2.FONT_HERSHEY_SIMPLEX, 1.05, (210, 205, 195), 2, cv2.LINE_AA)
            y, line = y + 48, w_
        else:
            line = (line + ' ' + w_).strip()
    cv2.putText(img, line, (90, y), cv2.FONT_HERSHEY_SIMPLEX, 1.05, (210, 205, 195), 2, cv2.LINE_AA)
    return img


def cover_crop(img, w, h, z):
    ih, iw = img.shape[:2]
    s = max(w / iw, h / ih) * z
    M = np.array([[s, 0, w / 2 - iw / 2 * s], [0, s, h / 2 - ih / 2 * s]], np.float32)
    return cv2.warpAffine(img, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def shot_at(t):
    return next((s for s in SHOTS if s[1] - 1e-6 <= t < s[2] - 1e-6), SHOTS[-1])


def render_frame(i):
    t = i / FPS
    m, a, b, src_in, z = shot_at(t)
    p = (t - a) / max(b - a, 1e-3)
    clip = CLIPS.setdefault(m, Clip(m))
    src = clip.frame(src_in + (t - a))
    zoom = z * (1 + 0.04 * p)  # zoom lento contínuo
    if src is None:
        panel = placeholder(m, t)
        bg_src = panel
    else:
        panel = cover_crop(src, PANEL_W, PANEL_H, zoom)
        bg_src = src
    # fundo: a própria cena ampliada, desfocada e escurecida
    bg = cover_crop(bg_src, W // 4, H // 4, 1.0)
    bg = cv2.GaussianBlur(bg, (0, 0), 6)
    bg = cv2.resize(bg, (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32) * 0.28
    frame = bg
    frame[PANEL_Y:PANEL_Y + PANEL_H] = panel.astype(np.float32)
    # contraste e cor de cinema
    x = frame / 255.0
    x = 0.5 + (x - 0.5) * 1.08
    x = x * np.array([1.03, 1.0, 0.95], np.float32)
    # flash branco curto em cada corte de bloco
    for c in [6.6, 20.2, 33.8, 46.4]:
        d = t - c
        if 0 <= d < 0.12:
            x = x + (1 - d / 0.12) * 0.55
    # grão
    rng = np.random.default_rng(i)
    g = rng.standard_normal((H // 3, W // 3)).astype(np.float32)
    x = x + cv2.resize(g, (W, H))[..., None] * 0.025
    # fade in / out
    if t < 0.25:
        x *= t / 0.25
    if t > TOTAL - 0.5:
        x *= max(0, (TOTAL - t) / 0.5)
    return (np.clip(x, 0, 1) * 255).astype(np.uint8)


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(D, 'video_noass.mp4')
    n = int(TOTAL * FPS)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                            '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium',
                            '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(n):
        enc.stdin.write(render_frame(i).tobytes())
    enc.stdin.close()
    enc.wait()
    print('ok', out, n)
