"""EDL + transcrição corrigida do Reels 'café comigo' (estética cinema / Lana Del Rey)."""
import json, os

W = os.path.dirname(os.path.abspath(__file__))
FPS = 30
OUT_W, OUT_H = 1080, 1920
PAD = 0.08

# silêncios detectados (-35dB, >=0.4s) no áudio original
SILENCES = [(8.370, 8.796), (16.249, 16.680), (17.025, 17.446), (21.474, 22.297),
            (22.891, 23.743), (24.446, 25.036), (29.793, 30.254), (31.322, 31.779),
            (32.849, 33.342), (47.144, 47.557), (48.700, 49.231)]
SRC_DUR = 59.2

COLD_OPEN = (50.22, 54.50)  # "Porque eu decidi, há um tempo, tirar um pouco dessa minha personalidade"


def keep_segments():
    segs, cur = [], 0.0
    for s, e in SILENCES:
        segs.append((cur, s + PAD))
        cur = e - PAD
    segs.append((cur, SRC_DUR))
    return [(round(a, 3), round(b, 3)) for a, b in segs]


# Correções da transcrição (índice -> texto), baseadas na legenda original queimada no vídeo
FIX = {0: 'Eu', 1: 'tô', 2: 'com', 8: 'tô', 14: 'de', 15: 'ficar', 18: 'quero', 19: 'a sua',
       28: 'pegar', 35: 'um', 36: 'cafezinho', 37: 'maravilhoso,', 38: 'gostinho', 41: 'gostinho',
       49: 'assisto,', 71: 'Ah,', 77: 'Tá', 78: 'com', 79: 'um', 84: 'não sei', 85: 'o', 86: 'mano.',
       87: 'Não', 88: 'tá', 89: 'defumado,', 90: 'tá?', 98: 'tá', 103: 'tá', 129: 'pra',
       166: 'eu absorvia', 172: 'Não', 209: 'enraizada,', 211: 'construída...'}
MERGE_DIGITANDO = (16, 17)   # "tanta extão" -> "digitando"
INSERT = [{'w': 'tá, tá, tá...', 's': 46.30, 'e': 46.95}]

HIGHLIGHT = {'saudade', 'opinião', 'maravilhoso', 'defumado', 'atenção', 'ajuda', 'amiga',
             'extremamente', 'importante', 'qualidade', 'doar', 'energia', 'absorvia',
             'remoendo', 'decidi', 'personalidade', 'identidade', 'enraizada', 'construída', 'sério'}


def words():
    raw = json.load(open(os.path.join(W, 'words.json')))
    out = []
    for i, o in enumerate(raw):
        o = dict(o)
        if i == MERGE_DIGITANDO[1]:
            continue
        if i == MERGE_DIGITANDO[0]:
            o['w'] = 'digitando,'
            o['e'] = raw[MERGE_DIGITANDO[1]]['e']
        if i in FIX:
            o['w'] = FIX[i]
        if i == 172:  # "Não" real começa depois do "tá, tá, tá"
            o['s'] = 46.95
        out.append(o)
    out += INSERT
    out.sort(key=lambda o: o['s'])
    for o in out:
        o['e'] = max(o['e'], o['s'] + 0.12)
    return out


# Linha do tempo de saída: lista de planos (shots) com enquadramento.
# zoom: (z_inicio, z_fim); cy: centro vertical do recorte (0..1 da altura de origem)
def build_shots():
    segs = keep_segments()
    # cortes "virtuais" (troca de enquadramento sem remover tempo) em respirações/frases
    virtual = [4.22, 12.0, 14.76, 19.18, 27.0, 35.04, 38.24, 40.28, 42.55, 44.25, 54.46, 56.78]
    pieces = []
    for a, b in segs:
        pts = [a] + [v for v in virtual if a + 0.6 < v < b - 0.6] + [b]
        pieces += list(zip(pts[:-1], pts[1:]))

    # ciclo de enquadramentos: aberto, médio, close (nunca dois iguais seguidos)
    looks = {
        'wide':  dict(zoom=(1.00, 1.05), cy=0.42),
        'med':   dict(zoom=(1.12, 1.15), cy=0.36),
        'close': dict(zoom=(1.24, 1.28), cy=0.30),
        'push':  dict(zoom=(1.06, 1.22), cy=0.33),
    }
    # momentos com enquadramento forçado (início da peça na origem -> look)
    forced = {8.716: 'med', 22.217: 'close', 25.0: 'close', 27.0: 'push', 33.262: 'wide',
              35.04: 'close', 47.477: 'push', 49.151: 'med', 54.46: 'close'}
    cycle = ['wide', 'med', 'wide', 'close']
    shots, ci, prev = [], 0, None
    t_out = 0.0
    # cold open
    shots.append(dict(src=COLD_OPEN, out=(0.0, COLD_OPEN[1] - COLD_OPEN[0]),
                      zoom=(1.20, 1.30), cy=0.31, tag='cold'))
    t_out = shots[-1]['out'][1]
    for a, b in pieces:
        look = None
        for k, v in forced.items():
            if abs(k - a) < 0.3:
                look = v
        if look is None:
            look = cycle[ci % len(cycle)]
            ci += 1
            if look == prev:
                look = cycle[ci % len(cycle)]
                ci += 1
        prev = look
        L = looks[look]
        shots.append(dict(src=(a, b), out=(round(t_out, 3), round(t_out + b - a, 3)),
                          zoom=L['zoom'], cy=L['cy'], tag=look))
        t_out += b - a
    return shots


def src_to_out(t, shots):
    """Mapeia tempo de origem -> tempo de saída (ignora o cold open)."""
    for s in shots[1:]:
        a, b = s['src']
        if a - 1e-6 <= t <= b + 1e-6:
            return s['out'][0] + (t - a)
    # dentro de um corte: gruda no próximo plano
    for s in shots[1:]:
        if s['src'][0] > t:
            return s['out'][0]
    return shots[-1]['out'][1]


if __name__ == '__main__':
    sh = build_shots()
    for s in sh:
        print(f"{s['out'][0]:6.2f}-{s['out'][1]:6.2f}  src {s['src'][0]:6.2f}-{s['src'][1]:6.2f}  {s['tag']:5s} z{s['zoom']}")
    print('total', sh[-1]['out'][1])
    print(' '.join(o['w'] for o in words()))


# Legenda antiga queimada (linhas 640-666 da origem 576x1024): a nova legenda fica por cima dela
SRC_W, SRC_H = 576, 1024
BAND_Y = 653.0
BAND_HALF = 26.0


def shot_at(t, shots):
    return next((s for s in shots if s['out'][0] - 1e-6 <= t < s['out'][1] + 1e-6), shots[-1])


def ease_io(p):
    import math
    return 0.5 - 0.5 * math.cos(math.pi * min(max(p, 0), 1))


def framing(t, shots):
    """(escala, centro_y_origem) do quadro de saída no tempo t."""
    s = shot_at(t, shots)
    p = (t - s['out'][0]) / max(s['out'][1] - s['out'][0], 1e-3)
    z0, z1 = s['zoom']
    z = z0 + (z1 - z0) * (ease_io(p) if s['tag'] == 'push' else p)
    sc = (OUT_W / SRC_W) * z
    half_h = (OUT_H / sc) / 2
    cy = min(max(SRC_H * s['cy'], half_h), SRC_H - half_h)
    return sc, cy


def band_y_out(t, shots):
    sc, cy = framing(t, shots)
    return OUT_H / 2 + (BAND_Y - cy) * sc
