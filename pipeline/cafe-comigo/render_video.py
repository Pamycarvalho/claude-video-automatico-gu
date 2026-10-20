"""Renderiza a imagem: planos/enquadramentos da EDL + look de película vintage (grade, halation,
grão, gate weave, flicker, poeira, queima de filme). Saída: vídeo sem áudio, sem legenda."""
import sys, os, subprocess, math
import numpy as np, cv2
from multiprocessing import Pool
from edl import build_shots, FPS, OUT_W, OUT_H, framing, BAND_Y, BAND_HALF

SRC = sys.argv[1]
OUT = sys.argv[2]
PREVIEW = len(sys.argv) > 3 and sys.argv[3] == 'preview'
W = os.path.dirname(os.path.abspath(__file__))

probe = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                        'stream=width,height', '-of', 'csv=p=0', SRC], capture_output=True, text=True)
SW, SH = map(int, probe.stdout.strip().split(','))
CACHE = os.path.join(W, f'frames_{SW}x{SH}.u8')


def decode():
    if os.path.exists(CACHE):
        return
    with open(CACHE + '.tmp', 'wb') as f:
        subprocess.run(['ffmpeg', '-v', 'error', '-i', SRC, '-vf', f'fps={FPS}', '-f', 'rawvideo',
                        '-pix_fmt', 'rgb24', '-'], stdout=f, check=True)
    os.rename(CACHE + '.tmp', CACHE)


SHOTS = build_shots()
TOTAL = SHOTS[-1]['out'][1]
NFR = int(round(TOTAL * FPS))
CUTS = [s['out'][0] for s in SHOTS[1:]]
BURNS = [(SHOTS[1]['out'][0], 1.0)]                     # cold open -> abertura
BURNS += [(s['out'][0], 0.55) for s in SHOTS if s['tag'] == 'push' and s['src'][0] > 26]  # "Sério"
FADE_OUT = 1.1


def rng(i, salt=0):
    return np.random.default_rng(i * 7919 + salt)


def smooth_noise(t, f, seed):
    # ruído suave determinístico (soma de senos)
    r = np.random.default_rng(seed)
    ph = r.uniform(0, 2 * np.pi, 3)
    return sum(math.sin(2 * np.pi * f * k * t + ph[k - 1]) / k for k in (1, 2, 3)) / 1.83


H, Wd = OUT_H, OUT_W
yy, xx = np.mgrid[0:H, 0:Wd].astype(np.float32)
_r = np.sqrt(((xx - Wd / 2) / (Wd / 2)) ** 2 * 0.9 + ((yy - H / 2) / (H / 2)) ** 2 * 0.75)
VIGNETTE = (1 - 0.15 * np.clip(_r - 0.35, 0, None) ** 1.6 / 0.9).clip(0.82, 1)[..., None]


def ease_io(p):
    return 0.5 - 0.5 * math.cos(math.pi * min(max(p, 0), 1))


def grade(img):
    x = img.astype(np.float32) / 255.0
    lum = (0.299 * x[..., 0] + 0.587 * x[..., 1] + 0.114 * x[..., 2])[..., None]
    x = lum + (x - lum) * 0.86                       # leve dessaturação (filme antigo)
    x = x ** 0.97
    x = 0.5 + (x - 0.5) * 1.06                       # contraste sutil
    x = x * np.array([1.05, 1.0, 0.90], np.float32) + np.array([0.012, 0.004, 0.0], np.float32)
    sh = (1 - lum) ** 2
    x = x + sh * np.array([0.030, 0.018, 0.004], np.float32)   # sombras quentes, pretos lavados
    x = 0.05 + x * 0.90                              # lift dos pretos / roll-off das altas
    # halation: brilho avermelhado em volta das altas luzes
    hl = np.clip((lum - 0.68) / 0.32, 0, 1)
    hl = cv2.GaussianBlur(hl, (0, 0), 16)[..., None]
    x = x + hl * np.array([0.22, 0.07, 0.02], np.float32)
    # bloom suave
    glow = cv2.GaussianBlur(x, (0, 0), 7)
    x = 1 - (1 - x) * (1 - glow * 0.10)
    return x


def film_burn(x, t, t0, strength):
    d = t - t0
    if not (-0.22 < d < 0.30):
        return x
    k = math.exp(-((d / 0.10) ** 2)) * strength
    cx = Wd * (0.85 - 0.6 * (d + 0.22) / 0.52)
    cy = H * 0.35
    g = np.exp(-(((xx - cx) / (Wd * 0.55)) ** 2 + ((yy - cy) / (H * 0.45)) ** 2))[..., None]
    leak = g * np.array([1.0, 0.55, 0.22], np.float32) * 1.3 + np.array([0.25, 0.12, 0.05], np.float32)
    return 1 - (1 - x) * (1 - np.clip(leak * k, 0, 1))


Y0, Y1 = int(BAND_Y - BAND_HALF - 22), int(BAND_Y + BAND_HALF + 22)
_rows = np.arange(Y0, Y1, dtype=np.float32)
_d = np.abs(_rows - BAND_Y) - BAND_HALF
BAND_ALPHA = (0.72 * np.clip(1 - _d / 18.0, 0, 1))[:, None, None]


def cover_old_caption(img):
    """Apaga a legenda rosa antiga (inpainting) e aplica uma faixa escura suave de cinema."""
    img = img.copy()
    crop = img[Y0:Y1]
    a = crop.astype(np.int16)
    m = (((a[..., 0] - a[..., 1]) > 38) & ((a[..., 2] - a[..., 1]) > 22)).astype(np.uint8)
    m = cv2.dilate(m, np.ones((5, 5), np.uint8), 2) * 255
    fixed = cv2.inpaint(np.ascontiguousarray(crop), m, 4, cv2.INPAINT_TELEA)
    fixed = cv2.GaussianBlur(fixed, (0, 0), 2.2)
    dark = (fixed.astype(np.float32) * 0.22 + np.array([12, 7, 6], np.float32))
    out = fixed.astype(np.float32) * (1 - BAND_ALPHA) + dark * BAND_ALPHA
    img[Y0:Y1] = np.clip(out, 0, 255).astype(np.uint8)
    return img


def render_frame(i):
    frames = np.memmap(CACHE, dtype=np.uint8, mode='r').reshape(-1, SH, SW, 3)
    t = i / FPS
    shot = next(s for s in SHOTS if s['out'][0] - 1e-6 <= t < s['out'][1] + 1e-6)
    p = (t - shot['out'][0]) / max(shot['out'][1] - shot['out'][0], 1e-3)
    src_t = shot['src'][0] + (t - shot['out'][0])
    fi = min(int(round(src_t * FPS)), frames.shape[0] - 1)
    img = np.asarray(frames[fi])

    s, cy = framing(t, SHOTS)
    # gate weave (oscilação da película)
    wx = 1.4 * smooth_noise(t, 0.9, 11)
    wy = 1.8 * smooth_noise(t, 0.7, 23)
    cx = SW * 0.5
    img = cover_old_caption(img)
    M = np.array([[s, 0, Wd / 2 - cx * s + wx], [0, s, H / 2 - cy * s + wy]], np.float32)
    fr = cv2.warpAffine(img, M, (Wd, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)

    x = grade(fr)
    x = x * VIGNETTE
    x = x * (1 + 0.013 * smooth_noise(t, 7.0, 5) + 0.006 * rng(i, 1).standard_normal())  # flicker

    # grão (mais forte nos meios-tons), granulado em meia resolução
    r = rng(i, 2)
    g = r.standard_normal((H // 2, Wd // 2)).astype(np.float32)
    g = cv2.resize(g, (Wd, H), interpolation=cv2.INTER_LINEAR)[..., None]
    lum = x.mean(axis=2, keepdims=True)
    x = x + g * 0.032 * (0.45 + 0.55 * (1 - np.abs(lum - 0.5) * 2))

    # poeira / fios de cabelo esporádicos
    if r.random() < 0.22:
        dust = np.zeros((H, Wd), np.float32)
        for _ in range(r.integers(1, 4)):
            px, py = int(r.uniform(0.08, 0.92) * Wd), int(r.uniform(0.08, 0.92) * H)
            if r.random() < 0.25:
                pts = np.cumsum(r.normal(0, 6, (12, 2)), axis=0).astype(np.int32) + [px, py]
                cv2.polylines(dust, [pts], False, 1.0, 1, cv2.LINE_AA)
            else:
                cv2.circle(dust, (px, py), int(r.integers(1, 4)), 1.0, -1, cv2.LINE_AA)
        dust = cv2.GaussianBlur(dust, (0, 0), 0.8)[..., None]
        x = x * (1 - dust * 0.55) + dust * 0.04 * (r.random() < 0.5)

    for t0, st in BURNS:
        x = film_burn(x, t, t0, st)

    # fade in (abertura) e fade para preto no fim
    if t < 0.35:
        x = x * (t / 0.35)
    if t > TOTAL - FADE_OUT:
        x = x * max(0.0, (TOTAL - t) / FADE_OUT) ** 1.5

    return (np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes()


if __name__ == '__main__':
    decode()
    idx = range(0, NFR, 10) if PREVIEW else range(NFR)
    rate = FPS / 10 if PREVIEW else FPS
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                            '-s', f'{Wd}x{H}', '-r', str(rate), '-i', '-', '-c:v', 'libx264',
                            '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p', OUT],
                           stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for n, buf in enumerate(pool.imap(render_frame, idx, chunksize=4)):
            enc.stdin.write(buf)
            if n % 150 == 0:
                print(f'frame {n}/{len(idx)}', flush=True)
    enc.stdin.close()
    enc.wait()
    print('ok', OUT, NFR, 'frames', TOTAL, 's')
