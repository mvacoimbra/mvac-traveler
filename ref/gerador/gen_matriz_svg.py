# Esquema de linhas e colunas da matriz (versao printed-wired, handwired), visto pelo lado da solda.
# uso: python gen_matriz_svg.py <saida.html> <saida.svg>
import math, sys
S = 4.0                                   # px por mm
XMIN, XMAX, YMIN, YMAX = -88.0, 88.0, -72.0, 72.0
W, H = (XMAX - XMIN)*S, (YMAX - YMIN)*S
STG = [0, 0, 4.76, 9.53, 4.76, 0]
KEYS = [(-56.806 + i*19.05, -16.29 + STG[i] + r*19.05, 0.0, i, r) for i in range(6) for r in range(4)]
T1, T2 = (44.031, -38.064, -15.0), (60.601, -48.704, 75.0)
PAD_C, PAD_D, D_END = (4.2, 1.5), (-3.5, -1.5), (-3.5, -9.6)

def panel(mirror, title, sub):
    def P(x, y): return ((-x if mirror else x) - XMIN)*S, (YMAX - y)*S
    def loc(k, p):
        a = math.radians(k[2]); c, s = math.cos(a), math.sin(a)
        return k[0] + p[0]*c - p[1]*s, k[1] + p[0]*s + p[1]*c
    def pts(lst): return ' '.join('%.1f,%.1f' % P(*p) for p in lst)
    o = []
    def key(k, cls='key'):
        o.append('<polygon class="%s" points="%s"/>' % (cls, pts([loc(k, c) for c in ((-7, -7), (7, -7), (7, 7), (-7, 7))])))
    def diode(k):
        a, b = loc(k, PAD_D), loc(k, D_END)
        o.append('<polyline class="leg" points="%s"/>' % pts([a, b]))
        o.append('<polygon class="dbody" points="%s"/>' % pts([loc(k, c) for c in ((-4.7, -3.6), (-2.3, -3.6), (-2.3, -8.0), (-4.7, -8.0))]))
        o.append('<polygon class="dband" points="%s"/>' % pts([loc(k, c) for c in ((-4.7, -6.9), (-2.3, -6.9), (-2.3, -8.0), (-4.7, -8.0))]))
    def dot(p, cls): o.append('<circle class="%s" cx="%.1f" cy="%.1f" r="3.4"/>' % ((cls,) + P(*p)))
    def text(p, s, cls, anchor):
        if mirror: anchor = {'start': 'end', 'end': 'start'}.get(anchor, anchor)
        o.append('<text class="%s" x="%.1f" y="%.1f" text-anchor="%s">%s</text>' % ((cls,) + P(*p) + (anchor, s)))
    for k in KEYS: key(k)
    key(T1, 'key thumb'); key(T2, 'key thumb')
    # linhas 1..4 (L1 = fileira de cima)
    for r in range(4):
        row = sorted([k for k in KEYS if k[4] == r], key=lambda k: k[3])
        ends = [loc(k, D_END) for k in row]
        x0, y0 = ends[0]
        o.append('<polyline class="row" points="%s"/>' % pts([(x0 - 11, y0)] + ends))
        text((x0 - 13, y0 - 1.6), 'L%d' % (4 - r), 'lab rowc', 'end')
    # colunas (C1 = a mais proxima dos polegares)
    for i in range(6):
        col = sorted([k for k in KEYS if k[3] == i], key=lambda k: k[4])
        pads = [loc(k, PAD_C) for k in col]
        top = (pads[-1][0], pads[-1][1] + 13)
        o.append('<polyline class="col" points="%s"/>' % pts([top] + pads[::-1]))
        text((top[0], top[1] + 2.2), 'C%d' % (6 - i), 'lab colc', 'middle')
    # polegares: colunas C1 e C2, linha 5 propria
    c1 = loc([k for k in KEYS if k[3] == 5 and k[4] == 0][0], PAD_C)
    c2 = loc([k for k in KEYS if k[3] == 4 and k[4] == 0][0], PAD_C)
    o.append('<polyline class="col" points="%s"/>' % pts([c1, (c1[0], -22.5), (57.0, -27.0), loc(T2, PAD_C)]))
    o.append('<polyline class="col" points="%s"/>' % pts([c2, (c2[0], -28.0), (33.0, -36.5), loc(T1, PAD_C)]))
    e1, e2 = loc(T1, D_END), loc(T2, D_END)
    o.append('<polyline class="row five" points="%s"/>' % pts([(14.0, -63.0), (44.0, -63.0), e1]))
    o.append('<polyline class="row five" points="%s"/>' % pts([(44.0, -63.0), (67.0, -64.5), e2]))
    text((12.0, -64.6), 'L5 (polegares)', 'lab fivec', 'end')
    for k in KEYS + [T1, T2]: diode(k)
    for k in KEYS: dot(loc(k, PAD_C), 'cdot'); dot(loc(k, PAD_D), 'pdot'); dot(loc(k, D_END), 'rdot')
    for k in (T1, T2): dot(loc(k, PAD_C), 'cdot'); dot(loc(k, PAD_D), 'pdot'); dot(loc(k, D_END), 'fdot')
    dot((44.0, -63.0), 'fdot')
    head = '<text class="ttl" x="%.1f" y="26">%s</text><text class="sub" x="%.1f" y="48">%s</text>' % (W/2, title, W/2, sub)
    return head + '<g transform="translate(0,52)">' + ''.join(o) + '</g>', W, H + 52

CSS = """
.wrapbg{fill:var(--k-bg)} .key{fill:var(--k-key);stroke:var(--k-keyline);stroke-width:1.2}
.thumb{fill:var(--k-thumb)} .row{fill:none;stroke:var(--k-row);stroke-width:3.2;stroke-linejoin:round;stroke-linecap:round}
.five{stroke:var(--k-five)} .col{fill:none;stroke:var(--k-col);stroke-width:3.2;stroke-linejoin:round;stroke-linecap:round}
.leg{fill:none;stroke:var(--k-leg);stroke-width:1.6} .dbody{fill:var(--k-dbody)} .dband{fill:var(--k-dband)}
.cdot{fill:var(--k-col)} .rdot{fill:var(--k-row)} .fdot{fill:var(--k-five)} .pdot{fill:var(--k-leg)}
.lab{font:700 15px system-ui,Segoe UI,sans-serif} .rowc{fill:var(--k-row)} .colc{fill:var(--k-col)} .fivec{fill:var(--k-five)}
.ttl{font:700 18px system-ui,Segoe UI,sans-serif;fill:var(--k-ink);text-anchor:middle}
.sub{font:400 14px system-ui,Segoe UI,sans-serif;fill:var(--k-muted);text-anchor:middle}
.leg-t{font:400 14px system-ui,Segoe UI,sans-serif;fill:var(--k-ink)}
"""
VARS_L = "--k-bg:#f6f4ef;--k-ink:#1d2330;--k-muted:#5d6676;--k-key:#e7e3da;--k-thumb:#dcd6ee;--k-keyline:#a9a294;--k-row:#1f5fbf;--k-five:#7a3fc4;--k-col:#c9570c;--k-leg:#5a5f6b;--k-dbody:#7b8494;--k-dband:#1d2330;"
VARS_D = "--k-bg:#171b24;--k-ink:#e9ecf2;--k-muted:#9aa4b5;--k-key:#262c3a;--k-thumb:#33294f;--k-keyline:#4a5367;--k-row:#6ea8ff;--k-five:#b98cff;--k-col:#ff9a4d;--k-leg:#aab2c2;--k-dbody:#7d8696;--k-dband:#ffffff;"
STYLE = ":root{%s}@media (prefers-color-scheme:dark){:root{%s}}%s" % (VARS_L, VARS_D, CSS)
VARS_T = ("--k-bg:transparent;--k-ink:var(--foreground);--k-muted:var(--muted-foreground);--k-key:color-mix(in srgb, var(--foreground) 11%, transparent);"
          "--k-thumb:color-mix(in srgb, var(--chart-4) 32%, transparent);--k-keyline:color-mix(in srgb, var(--foreground) 34%, transparent);--k-row:var(--chart-1);"
          "--k-five:var(--chart-4);--k-col:var(--chart-2);--k-leg:var(--muted-foreground);--k-dbody:var(--muted-foreground);--k-dband:var(--foreground);")
STYLE_T = ":root{%s}%s" % (VARS_T, CSS)

def legend(w):
    it = [('col', 'Coluna (C1 a C6): fio encapado ligando um pino de cada switch'),
          ('row', 'Linha (L1 a L4): as pernas dos diodos emendadas'),
          ('row five', 'Linha 5: só os dois polegares, com pino próprio no Arduino')]
    o = []; y = 18
    for cls, t in it:
        o.append('<line class="%s" x1="20" y1="%d" x2="64" y2="%d"/><text class="leg-t" x="76" y="%d">%s</text>' % (cls, y, y, y + 5, t)); y += 26
    o.append('<rect class="dbody" x="34" y="%d" width="18" height="10"/><rect class="dband" x="47" y="%d" width="5" height="10"/>' % (y - 5, y - 5))
    o.append('<text class="leg-t" x="76" y="%d">Diodo: a faixa fica virada para o fio da linha (COL2ROW)</text>' % (y + 5)); y += 26
    o.append('<text class="leg-t" x="20" y="%d">Onde uma coluna cruza uma linha não há ligação: só há contato nos pontos marcados.</text>' % (y + 5)); y += 26
    o.append('<text class="leg-t" x="20" y="%d">Cada C e cada L sobe até um pino do Arduino (6 + 5 = 11 pinos).</text>' % (y + 5)); y += 20
    return ''.join(o), y

pa, w, h = panel(True, 'Metade esquerda, vista por baixo', 'lado da solda, do jeito que você enxerga soldando')
pb, _, _ = panel(False, 'Metade direita, vista por baixo', 'lado da solda, espelhada em relação à esquerda')
lg, lh = legend(w)
def svg(inner, ww, hh, style=True):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %.0f %.0f" role="img">' % (ww, hh)
            + ('<style>%s</style>' % STYLE if style else '') + '<rect class="wrapbg" width="100%" height="100%"/>' + inner + '</svg>')
html = ('<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>Esquema da matriz</title><style>%s .g{display:flex;flex-direction:column;gap:14px}.g svg{width:100%%;height:auto;display:block}'
        '.wrapbg{display:none}</style></head><body>'
        '<div class="g">%s%s%s</div></body></html>') % (STYLE_T, svg(pa, w, h, False), svg(pb, w, h, False), svg(lg, w, lh, False))
open(sys.argv[1], 'w', encoding='utf-8').write(html)
stack = pa + '<g transform="translate(0,%.0f)">%s</g><g transform="translate(0,%.0f)">%s</g>' % (h + 10, pb, 2*h + 24, lg)
open(sys.argv[2], 'w', encoding='utf-8').write(svg(stack, w, 2*h + 24 + lh + 10))
print('ok', w, h, lh)
