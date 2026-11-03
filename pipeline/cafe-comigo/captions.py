"""Gera legenda karaokê (.ass) em Story Script + .srt, no tempo da EDL."""
import os, re
from edl import build_shots, words, src_to_out, COLD_OPEN, HIGHLIGHT, band_y_out

W = os.path.dirname(os.path.abspath(__file__))
SHOTS = build_shots()
TOTAL = SHOTS[-1]['out'][1]

CREAM = '&H00DCE9F3'    # #F3E9DC (BGR no ASS)
CHERRY = '&H003A1EC2'   # #C21E3A
SHADOW = '&H64100A0A'


def ts(t):
    t = max(0, t)
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f'{int(h)}:{int(m):02d}:{s:05.2f}'


def srt_ts(t):
    ms = int(round(t * 1000))
    return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


def timeline():
    ws = words()
    out = []
    # cold open: palavras do trecho 50.22-54.50 no início
    for o in ws:
        if COLD_OPEN[0] <= o['s'] < COLD_OPEN[1]:
            out.append(dict(w=o['w'], s=o['s'] - COLD_OPEN[0], e=min(o['e'], COLD_OPEN[1]) - COLD_OPEN[0]))
    for o in ws:
        s, e = src_to_out(o['s'], SHOTS), src_to_out(o['e'], SHOTS)
        if e - s < 0.08:
            e = s + 0.12
        out.append(dict(w=o['w'], s=s, e=e))
    return out


def groups(ws, max_words=3, max_chars=20):
    gs, cur = [], []
    for o in ws:
        if cur and (len(cur) >= max_words or len(' '.join(c['w'] for c in cur + [o])) > max_chars
                    or o['s'] - cur[-1]['e'] > 0.45):
            gs.append(cur)
            cur = []
        cur.append(o)
        if re.search(r'[,.?!…]$', o['w']) or o['w'].endswith('...'):
            gs.append(cur)
            cur = []
    if cur:
        gs.append(cur)
    return gs


def clean(w):
    return w.lower().replace('"', '')


def key(w):
    return re.sub(r'[^\wà-ú]', '', w.lower())


def main():
    ws = timeline()
    gs = groups(ws)
    ev = []
    for g in gs:
        g_end = g[-1]['e'] + 0.12
        for i, o in enumerate(g):
            st = o['s']
            en = g[i + 1]['s'] if i + 1 < len(g) else g_end
            parts = []
            for j, p in enumerate(g):
                txt = clean(p['w'])
                hot = any(h in key(p['w']) for h in HIGHLIGHT)
                if j == i:
                    sc = 118 if hot else 112
                    parts.append(f'{{\\c{CHERRY}\\fscx{sc}\\fscy{sc}\\t(0,100,\\fscx100\\fscy100)}}{txt}{{\\c{CREAM}\\fscx100\\fscy100}}')
                elif j < i:
                    parts.append(txt)
                else:
                    parts.append(f'{{\\alpha&H60&}}{txt}{{\\alpha&H00&}}')
            ev.append((st, en, ' '.join(parts)))
    # remove sobreposição e emenda buracos curtos (evita a legenda piscar)
    ev.sort()
    for k in range(len(ev) - 1):
        gap = ev[k + 1][0] - ev[k][1]
        if gap < 0 or gap < 0.5:
            ev[k] = (ev[k][0], ev[k + 1][0], ev[k][2])

    hdr = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Karaoke,Story Script,112,{CREAM},{CREAM},&H00140C0A,{SHADOW},0,0,0,0,100,100,1,0,1,3,3,2,110,110,380,1
Style: Title,Story Script,92,{CREAM},{CREAM},&H00140C0A,{SHADOW},0,0,0,0,100,100,2,0,1,1.6,2,8,110,110,250,1
Style: Headline,DM Serif Display,100,{CREAM},{CREAM},&H00140C0A,&H78000000,0,1,0,0,100,100,0,0,1,2.4,4,5,90,90,0,1
Style: End,Story Script,120,{CREAM},{CREAM},&H00140C0A,&H00000000,0,0,0,0,100,100,2,0,1,0,0,5,110,110,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    for st, en, txt in ev:
        y1, y2 = band_y_out(st + 0.01, SHOTS) + 6, band_y_out(max(st + 0.01, en - 0.01), SHOTS) + 6
        pos = f'\\pos(540,{y1:.0f})' if abs(y2 - y1) < 2 else f'\\move(540,{y1:.0f},540,{y2:.0f})'
        lines.append(f'Dialogue: 1,{ts(st)},{ts(en)},Karaoke,,0,0,0,,{{\\an5{pos}\\blur0.6}}{txt}')
    t1 = SHOTS[1]['out'][0]
    lines.append(f'Dialogue: 0,{ts(t1 + 0.97)},{ts(t1 + 4.3)},Title,,0,0,0,,{{\\fad(600,700)\\blur0.8}}um café comigo')
    # headline dos 5 primeiros segundos (sobre degradê escuro no topo, para ler na parede clara)
    HL_END = 5.0
    steps = 110
    for k in range(steps):
        y0 = 380 + k * 4
        a = int(0x5A + (0xFF - 0x5A) * ((k + 1) / steps) ** 1.4)
        lines.append(f'Dialogue: 0,{ts(0.10)},{ts(HL_END)},Headline,,0,0,0,,'
                     f'{{\\an7\\pos(-40,{y0})\\1c&H000000&\\alpha&H{a:02X}&\\bord0\\shad0\\blur0\\fad(300,400)\\p1}}'
                     f'm 0 0 l 1160 0 1160 4 0 4{{\\p0}}')
    lines.append(f'Dialogue: 0,{ts(0.10)},{ts(HL_END)},Headline,,0,0,0,,'
                 '{\\an7\\pos(-40,-40)\\1c&H000000&\\alpha&H5A&\\bord0\\shad0\\blur0\\fad(300,400)\\p1}'
                 'm 0 0 l 1160 0 1160 420 0 420{\\p0}')
    for k, (txt, y, extra) in enumerate([('eu deixei de ser', 300, ''), ('a amiga que', 410, ''),
                                          ('absorve tudo.', 535, f'\\c{CHERRY}\\fs116')]):
        st = 0.25 + 0.22 * k
        lines.append(f'Dialogue: 2,{ts(st)},{ts(HL_END)},Headline,,0,0,0,,'
                     f'{{\\an5\\move(540,{y + 22},540,{y},0,520)\\fad(380,400)\\blur0.5{extra}}}{txt}')
    lines.append(f'Dialogue: 0,{ts(TOTAL - 1.05)},{ts(TOTAL)},End,,0,0,0,,{{\\fad(350,0)\\blur0.6}}continua...')
    open(os.path.join(W, 'legendas.ass'), 'w').write(hdr + '\n'.join(lines) + '\n')

    srt = []
    for n, g in enumerate(gs, 1):
        end = g[-1]['e'] + 0.12
        if n < len(gs):
            end = min(end, gs[n][0]['s'])
        srt.append(f"{n}\n{srt_ts(g[0]['s'])} --> {srt_ts(end)}\n{' '.join(clean(o['w']) for o in g)}\n")
    open(os.path.join(W, 'legendas.srt'), 'w').write('\n'.join(srt))
    print(len(ev), 'eventos,', len(gs), 'frases')


if __name__ == '__main__':
    main()
