# Gera o guia do scratch (HTML para imprimir em PDF): camadas do keymap, pinagem, diagrama da solda, reset e gravacao.
# uso: python gerar_guia.py   (na pasta scratch/guia; depois imprimir guia-scratch.html em PDF, ver imprimir.sh)
import math, os, re
AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.normpath(os.path.join(AQUI, '..', '..'))
REPO = 'https://github.com/mvacoimbra/mvac-traveler'

# ---------------- keymap (lido do firmware) ----------------
src = open(os.path.join(RAIZ, 'firmware', 'qmk', 'mvac_traveler', 'keymaps', 'mvac', 'keymap.c'), encoding='utf-8').read()
src = re.sub(r'//.*', '', src)
def split_top(s):
    out, d, cur = [], 0, ''
    for ch in s:
        d += ch == '('; d -= ch == ')'
        if ch == ',' and d == 0: out.append(cur.strip()); cur = ''
        else: cur += ch
    if cur.strip(): out.append(cur.strip())
    return out
LAYERS = []
for m in re.finditer(r'\[(\w+)\]\s*=\s*LAYOUT\(', src):
    i, d = m.end(), 1
    j = i
    while d: d += {'(': 1, ')': -1}.get(src[j], 0); j += 1
    LAYERS.append((m.group(1), split_top(src[i:j - 1])))
assert [n for n, _ in LAYERS] == ['_BASE', '_NUM', '_NAV', '_SYS'] and all(len(k) == 52 for _, k in LAYERS)

LEG = {'KC_GRV': '`', 'KC_CAPS': 'Caps', 'KC_TAB': 'Tab', 'KC_BSLS': '\\', 'KC_QUOT': "'", 'KC_LSFT': 'Shift', 'KC_RSFT': 'Shift',
       'KC_COMM': ',', 'KC_DOT': '.', 'KC_SLSH': '/', 'KC_SCLN': ';', 'KC_LGUI': 'Win', 'KC_BSPC': 'Bksp', 'KC_ENT': 'Enter',
       'KC_SPC': 'Espaço', 'KC_ESC': 'Esc', 'KC_NUM': 'NumLk', 'KC_DEL': 'Del', 'KC_HOME': 'Home', 'KC_END': 'End',
       'KC_PGUP': 'PgUp', 'KC_PGDN': 'PgDn', 'KC_LEFT': '←', 'KC_RGHT': '→', 'KC_UP': '↑', 'KC_DOWN': '↓',
       'KC_EXLM': '!', 'KC_AT': '@', 'KC_HASH': '#', 'KC_DLR': '$', 'KC_PERC': '%', 'KC_CIRC': '^', 'KC_AMPR': '&',
       'KC_ASTR': '*', 'KC_LPRN': '(', 'KC_RPRN': ')', 'KC_UNDS': '_', 'KC_LBRC': '[', 'KC_RBRC': ']', 'KC_LCBR': '{',
       'KC_RCBR': '}', 'KC_BRID': 'Brilho -', 'KC_BRIU': 'Brilho +', 'KC_SLEP': 'Dormir', 'KC_PWR': 'Desligar',
       'KC_VOLD': 'Vol -', 'KC_VOLU': 'Vol +', 'KC_MUTE': 'Mudo', 'KC_MPRV': 'Faixa ant.', 'KC_MNXT': 'Próx. faixa',
       'KC_MSTP': 'Parar', 'KC_MPLY': 'Play', 'QK_BOOT': 'RESET', 'QK_RBT': 'Reiniciar', 'DB_TOGG': 'Debug',
       'KC_PMNS': '-', 'KC_PSLS': '/', 'KC_PPLS': '+', 'KC_PAST': '*', 'KC_PDOT': '.', 'KC_PEQL': '='}
MOD = {'LCTL': 'Ctrl', 'RCTL': 'Ctrl', 'LSFT': 'Shift', 'RSFT': 'Shift', 'LALT': 'Alt', 'RALT': 'AltGr', 'LGUI': 'Win', 'RGUI': 'Win'}
NOME = {'_BASE': 'BASE', '_NUM': 'NUM', '_NAV': 'NAV', '_SYS': 'SYS'}
def legenda(kc):
    """(texto principal, texto de segurar, tipo)"""
    kc = kc.strip()
    if kc in ('_______', 'KC_TRNS'): return '', '', 'trns'
    if kc in ('KC_NO', 'XXXXXXX'): return '', '', 'none'
    m = re.match(r'LT\((\w+),\s*(\w+)\)$', kc)
    if m: return legenda(m[2])[0], 'segurar: ' + NOME.get(m[1], m[1]), 'lt'
    m = re.match(r'(\w+)_T\((\w+)\)$', kc)
    if m: return legenda(m[2])[0], 'segurar: ' + MOD.get(m[1], m[1]), 'mt'
    m = re.match(r'KC_P(\d)$', kc)
    if m: return m[1], 'num', 'num'
    if kc in ('KC_PMNS', 'KC_PSLS', 'KC_PPLS', 'KC_PAST', 'KC_PDOT', 'KC_PEQL'): return LEG[kc], 'num', 'num'
    if kc in LEG: return LEG[kc], '', 'boot' if kc == 'QK_BOOT' else 'kc'
    m = re.match(r'KC_(F\d+|[A-Z0-9])$', kc)
    if m: return m[1], '', 'kc'
    return kc.replace('KC_', ''), '', 'kc'

# ---------------- geometria (a mesma do CAD e da pagina de teste) ----------------
DX, STG = 82, [0, 0, 4.76, 9.53, 4.76, 0]
POS = [None] * 52
for r in range(4):
    for i in range(6):
        x, y = -56.806 + i * 19.05, -16.29 + STG[i] + (3 - r) * 19.05
        POS[r * 12 + i] = (-DX + x, y, 0, 1)
        j = 5 - i
        POS[r * 12 + 6 + j] = (DX - x, y, 0, 1)
T1, T2 = (44.031, -38.064, -15, 1), (60.601, -48.704, 75, 1.25)
POS[48] = (-DX + T1[0], T1[1], T1[2], 1); POS[49] = (-DX + T2[0], T2[1], T2[2], 1.25)
POS[50] = (DX - T2[0], T2[1], -T2[2], 1.25); POS[51] = (DX - T1[0], T1[1], -T1[2], 1)

def esc(s): return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
def teclado(keys, segurar=()):
    o = ['<svg class="kb" viewBox="-152 -64 304 128" xmlns="http://www.w3.org/2000/svg">']
    for i, (x, y, rot, w) in enumerate(POS):
        txt, sub, tipo = legenda(keys[i])
        cls = 'k ' + tipo + (' hold' if i in segurar else '')
        ww = 18 + (w - 1) * 19.05
        o.append('<g class="%s" transform="translate(%.2f %.2f) rotate(%g)">' % (cls, x, -y, -rot))
        o.append('<rect x="%.2f" y="-9" width="%.2f" height="18" rx="2.2"/>' % (-ww / 2, ww))
        fs = 4.2 if len(txt) <= 3 else 3.3 if len(txt) <= 6 else 2.6
        if i in segurar: txt, sub, fs = 'segure', 'esta tecla', 3.3
        o.append('<text class="t" y="%.1f" font-size="%.1f">%s</text>' % (1.4 if sub else 1.5, fs, esc(txt)))
        if sub: o.append('<text class="s" y="6.6">%s</text>' % esc(sub))
        o.append('</g>')
    o.append('</svg>')
    return ''.join(o)

base = LAYERS[0][1]
def segura(nome):
    return [i for i, k in enumerate(base) if re.match(r'LT\(%s,' % nome, k.strip())]

# ---------------- diagrama da solda (reaproveita o gerador do esquema) ----------------
g = open(os.path.join(RAIZ, 'ref', 'gerador', 'gen_matriz_svg.py'), encoding='utf-8').read()
g = g[:g.index('CSS = """')]
g = g.replace("'L%d' % (4 - r)", "ROT['L%d' % (4 - r)]").replace("'C%d' % (6 - i)", "ROT['C%d' % (6 - i)]").replace("'L5 (polegares)'", "ROT['L5'] + ' (polegares)'")
assert g.count('ROT[') == 3
PINO = {'C1': '10', 'C2': 'A2', 'C3': 'A1', 'C4': 'A0', 'C5': '15', 'C6': '14', 'L1': 'TXO', 'L2': '2', 'L3': '9', 'L4': '16', 'L5': 'A3'}
ns = {'ROT': {k: '%s %s' % (k, v) for k, v in PINO.items()}}
exec(g, ns)
def solda(mirror, titulo, sub):
    inner, w, h = ns['panel'](mirror, titulo, sub)
    return '<svg class="solda" viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg">%s</svg>' % (w, h, inner)

# ---------------- Pro Micro ----------------
ESQ = ['TXO', 'RXI', 'GND', 'GND', '2', '3', '4', '5', '6', '7', '8', '9']
DIR = ['RAW', 'GND', 'RST', 'VCC', 'A3', 'A2', 'A1', 'A0', '15', '14', '16', '10']
FUN = {'TXO': ('L1', 'pr'), '2': ('L2', 'pr'), '9': ('L3', 'pr'), '16': ('L4', 'pr'), 'A3': ('L5 polegares', 'pr'),
       '10': ('C1', 'pc'), 'A2': ('C2', 'pc'), 'A1': ('C3', 'pc'), 'A0': ('C4', 'pc'), '15': ('C5', 'pc'), '14': ('C6', 'pc'),
       'RXI': ('dado: jack 2', 'pj'), 'VCC': ('VCC: jack 1', 'pj'), 'RST': ('reset (página 7)', 'px')}
def promicro():
    o = ['<svg class="pm" viewBox="40 0 440 470" xmlns="http://www.w3.org/2000/svg">']
    o.append('<rect class="usb" x="225" y="10" width="70" height="38" rx="6"/><text class="pl" x="260" y="34" text-anchor="middle">USB-C</text>')
    o.append('<rect class="board" x="185" y="40" width="150" height="420" rx="10"/>')
    for k, (lista, x, lado) in enumerate(((ESQ, 205, 'e'), (DIR, 315, 'd'))):
        for n, p in enumerate(lista):
            y = 80 + n * 33
            f = FUN.get(p)
            gnd = p == 'GND'
            cls = (f[1] if f else 'pg' if gnd else 'po')
            o.append('<circle class="pin %s" cx="%d" cy="%d" r="9"/>' % (cls, x, y))
            tx = x + 18 if lado == 'e' else x - 18
            o.append('<text class="pn" x="%d" y="%d" text-anchor="%s">%s</text>' % (tx, y + 5, 'start' if lado == 'e' else 'end', p))
            lx = x - 22 if lado == 'e' else x + 22
            lab = f[0] if f else ('GND: jack 4' if gnd and lado == 'e' and n == 2 else 'GND' if gnd else 'sem uso')
            o.append('<text class="fn %s" x="%d" y="%d" text-anchor="%s">%s</text>' % (cls, lx, y + 5, 'end' if lado == 'e' else 'start', lab))
    o.append('</svg>')
    return ''.join(o)

# ---------------- pagina ----------------
CSS = r"""
@page { size: A4; margin: 13mm 13mm 14mm; }
* { box-sizing: border-box; }
body { font: 10.5pt/1.45 "Segoe UI", system-ui, sans-serif; color: #1d2330; margin: 0; }
h1 { font-size: 26pt; margin: 0 0 2mm; letter-spacing: -0.5px; }
h2 { font-size: 15pt; margin: 0 0 3mm; padding-bottom: 1.5mm; border-bottom: 2px solid #1d2330; }
h3 { font-size: 11.5pt; margin: 5mm 0 1.5mm; }
p, li { margin: 0 0 1.6mm; }
ul, ol { margin: 0 0 2mm; padding-left: 5.5mm; }
.page { page-break-after: always; }
.page:last-child { page-break-after: auto; }
.lead { font-size: 12.5pt; color: #3a4253; margin-bottom: 6mm; }
.muted { color: #5e6676; }
.box { border: 1.5px solid #c9c3b6; border-radius: 3mm; padding: 3.5mm 4.5mm; margin: 3mm 0; background: #faf8f3; }
.warn { border-color: #c0392b; background: #fdf1ef; }
.warn b { color: #a02a1e; }
table { border-collapse: collapse; width: 100%; margin: 2mm 0 3mm; font-size: 10pt; }
th, td { border: 1px solid #cfc9bd; padding: 1.4mm 2.4mm; text-align: left; vertical-align: top; }
th { background: #efebe2; }
code { font: 9.5pt Consolas, monospace; background: #efebe2; padding: 0 1mm; border-radius: 1mm; }
.url { font: 600 13pt Consolas, monospace; }
.layer { margin: 0 0 5mm; break-inside: avoid; }
.layer h3 { margin: 0 0 1mm; }
svg.kb { width: 100%; height: auto; }
.k rect { fill: #f3f0e8; stroke: #8f8676; stroke-width: .45; }
.k text { text-anchor: middle; font-family: "Segoe UI", sans-serif; }
.k .t { font-weight: 700; fill: #1d2330; }
.k .s { font-size: 2.3px; fill: #6a5f4c; }
.k.lt rect { fill: #e3ecfb; stroke: #2b63d9; }
.k.lt .s { fill: #2b63d9; font-weight: 700; }
.k.mt .s { fill: #7a3fc4; font-weight: 700; }
.k.num rect { fill: #e8f5ec; }
.k.trns rect { fill: #ffffff; stroke: #d6d0c4; stroke-dasharray: 1.2 1; }
.k.none rect { fill: #ffffff; stroke: #e2ddd3; }
.k.boot rect { fill: #fde3df; stroke: #c0392b; stroke-width: .9; }
.k.boot .t { fill: #a02a1e; }
.k.hold rect { fill: #2b63d9; stroke: #1d47a6; stroke-dasharray: none; }
.k.hold .t, .k.hold .s { fill: #ffffff; }
.legend { display: flex; flex-wrap: wrap; gap: 2mm 6mm; font-size: 9pt; color: #3a4253; margin: 1mm 0 4mm; }
.sw { display: inline-block; width: 4mm; height: 3mm; border: 1px solid #8f8676; border-radius: .8mm; vertical-align: -0.4mm; margin-right: 1.2mm; }
svg.solda { width: 100%; height: auto; max-height: 205mm; }
svg.pm { width: 100%; height: auto; max-height: 108mm; display: block; margin: 0 auto 2mm; }
.pm .board { fill: #1f3b2f; } .pm .usb { fill: #b9bcc2; }
.pm .pl { font: 600 13px "Segoe UI", sans-serif; fill: #1d2330; } .pm .pl.dim { fill: #cfe7da; }
.pm .pin { stroke: #fff; stroke-width: 2; } .pm .pin.po { fill: #8a8f99; } .pm .pin.pr { fill: #1f5fbf; } .pm .pin.pc { fill: #c9570c; }
.pm .pin.pj { fill: #2f9e6a; } .pm .pin.pg { fill: #1d2330; } .pm .pin.px { fill: #c0392b; }
.pm .pn { font: 700 12px Consolas, monospace; fill: #fff; }
.pm .fn { font: 700 13px "Segoe UI", sans-serif; } .pm .fn.pr { fill: #1f5fbf; } .pm .fn.pc { fill: #c9570c; } .pm .fn.pj { fill: #2f9e6a; }
.pm .fn.pg { fill: #1d2330; } .pm .fn.po { fill: #9aa0aa; font-weight: 400; } .pm .fn.px { fill: #c0392b; }
.cols2 { display: grid; grid-template-columns: 1fr 1fr; gap: 6mm; }
.wrapbg { display: none; }
:root { --k-ink: #1d2330; --k-muted: #5e6676; --k-key: #f3f0e8; --k-thumb: #e6def5; --k-keyline: #8f8676; --k-row: #1f5fbf;
        --k-five: #7a3fc4; --k-col: #c9570c; --k-leg: #5a5f6b; --k-dbody: #7b8494; --k-dband: #1d2330; }
.key { fill: var(--k-key); stroke: var(--k-keyline); stroke-width: 1.2; } .thumb { fill: var(--k-thumb); }
.row { fill: none; stroke: var(--k-row); stroke-width: 3.2; stroke-linejoin: round; stroke-linecap: round; }
.five { stroke: var(--k-five); } .col { fill: none; stroke: var(--k-col); stroke-width: 3.2; stroke-linejoin: round; stroke-linecap: round; }
.leg { fill: none; stroke: var(--k-leg); stroke-width: 1.6; } .dbody { fill: var(--k-dbody); } .dband { fill: var(--k-dband); }
.cdot { fill: var(--k-col); } .rdot { fill: var(--k-row); } .fdot { fill: var(--k-five); } .pdot { fill: var(--k-leg); }
.lab { font: 700 15px "Segoe UI", sans-serif; } .rowc { fill: var(--k-row); } .colc { fill: var(--k-col); } .fivec { fill: var(--k-five); }
.ttl { font: 700 18px "Segoe UI", sans-serif; fill: var(--k-ink); text-anchor: middle; }
.sub { font: 400 14px "Segoe UI", sans-serif; fill: var(--k-muted); text-anchor: middle; }
"""

LEGENDA = ('<div class="legend"><span><i class="sw" style="background:#e3ecfb;border-color:#2b63d9"></i>segurar troca de camada</span>'
           '<span><i class="sw" style="background:#f3f0e8"></i>roxo embaixo: segurar vira modificador</span>'
           '<span><i class="sw" style="background:#2b63d9;border-color:#1d47a6"></i>a tecla que você segura para ver esta camada</span>'
           '<span><i class="sw" style="background:#fff;border-style:dashed"></i>vazia tracejada: faz o mesmo da BASE</span>'
           '<span><i class="sw" style="background:#fff;border-color:#e2ddd3"></i>vazia: não faz nada</span></div>')

def camada(nome, titulo, texto):
    keys = dict(LAYERS)[nome]
    s = segura(nome) if nome != '_BASE' else []
    return '<div class="layer"><h3>%s</h3><p class="muted">%s</p>%s</div>' % (titulo, texto, teclado(keys, s))

pag = []
pag.append('''<section class="page">
<h1>mvac-traveler scratch</h1>
<p class="lead">Teclado split de 52 teclas (26 por metade), com fio, Cherry MX, um Arduino Pro Micro em cada metade e firmware QMK.
Foi o primeiro protótipo impresso da série, montado para treinar solda com fio magnético.</p>

<h3>Repositório</h3>
<p class="url">%s</p>
<p>Tudo o que está neste guia, e mais: modelo 3D, firmware, keymap, ferramentas de teste. A pasta deste teclado é <code>scratch</code>, e o
firmware dele é o modelo <code>scratch</code> em <code>firmware</code>.</p>

<div class="box warn"><p><b>Antes de tudo</b></p><ul>
<li><b>O cabo USB vai sempre no lado esquerdo.</b> O direito recebe tudo pelo cabo entre as metades.</li>
<li><b>Nunca conecte ou desconecte o cabo entre as metades com o USB ligado.</b> Ao entrar ou sair, o plugue encosta o 5 V no
terra e pode queimar o Arduino. Primeiro tire o USB, depois mexa no cabo do meio.</li>
<li>O cabo entre as metades pode ser de fone comum, P2 de 3 ou 4 polos, macho nas duas pontas.</li></ul></div>

<h3>O que tem neste guia</h3>
<ol><li>Mapa das quatro camadas do keymap (páginas 2 e 3)</li>
<li>Pinagem do Arduino e do jack (página 4)</li>
<li>Diagrama da solda das duas metades (páginas 5 e 6)</li>
<li>Como resetar cada lado e gravar um firmware novo (página 7)</li>
<li>Como mudar o layout (página 8)</li></ol>

<h3>Estado das placas</h3>
<p>As duas metades funcionam. O Arduino da esquerda perdeu as trilhas dos furos 3 a 8 numa dessolda (o chip está bom), então a
pinagem usa só os 12 furos que sobraram, e por isso ela parece fora de ordem. O da direita usa a mesma pinagem.</p>
</section>''' % REPO)

pag.append('<section class="page"><h2>1. Camadas do keymap</h2>' + LEGENDA +
           camada('_BASE', 'BASE', 'A camada normal. Segurando A, S, D, F (ou J, K, L, ;) eles viram Ctrl, Shift, Alt e Win; tocando, digitam a letra.') +
           camada('_NUM', 'NUM (segure o Espaço)', 'Números de função, símbolos à esquerda e teclado numérico à direita. O 0 do teclado numérico fica no polegar de fora da direita.') +
           '</section>')
pag.append('<section class="page"><h2>1. Camadas do keymap (continuação)</h2>' + LEGENDA +
           camada('_NAV', 'NAV (segure o Enter, polegar de fora da direita)', 'Setas e navegação à direita, mídia, volume e brilho à esquerda.') +
           camada('_SYS', 'SYS (segure o Esc)', 'Só manutenção. Segurando Esc e tocando a tecla do canto (RESET), o lado esquerdo entra no modo de gravação. Reiniciar reinicia o teclado.') +
           '</section>')

pag.append('''<section class="page"><h2>2. Pinagem</h2>
<p class="muted">Arduino visto de cima, com o USB para cima. Azul: linhas; laranja: colunas; verde: cabo entre as metades; cinza: sem uso.</p>
<div class="pmwrap">%s</div>
<div class="cols2"><div>
<h3>Matriz (igual nas duas metades)</h3>
<table><tr><th>Fio</th><th>Furo</th><th>Fio</th><th>Furo</th></tr>
<tr><td>C1 (coluna mais perto dos polegares)</td><td><b>10</b></td><td>L1 (fileira de cima)</td><td><b>TXO</b></td></tr>
<tr><td>C2</td><td><b>A2</b></td><td>L2</td><td><b>2</b></td></tr>
<tr><td>C3</td><td><b>A1</b></td><td>L3</td><td><b>9</b></td></tr>
<tr><td>C4</td><td><b>A0</b></td><td>L4</td><td><b>16</b></td></tr>
<tr><td>C5</td><td><b>15</b></td><td>L5 (polegares)</td><td><b>A3</b></td></tr>
<tr><td>C6 (coluna de fora)</td><td><b>14</b></td><td>Dado do cabo</td><td><b>RXI</b></td></tr></table>
<ul><li>As colunas contam a partir dos polegares. Na metade direita, que é espelhada, a C1 é a do 6, Y, H, N.</li>
<li>Polegar de dentro na C1, polegar de fora na C2.</li>
<li>Os nomes dos furos estão impressos na placa do Arduino.</li></ul>
</div><div>
<h3>Jack do cabo entre as metades (PJ-392A)</h3>
<table><tr><th>Pino do jack</th><th>Contato do plugue</th><th>Arduino</th></tr>
<tr><td>1</td><td>ponta</td><td>VCC</td></tr><tr><td>2</td><td>primeiro anel</td><td>RXI</td></tr>
<tr><td>3</td><td>segundo anel</td><td>livre</td></tr><tr><td>4</td><td>corpo, junto da rosca</td><td>GND</td></tr></table>
<p class="muted">Igual nas duas metades. Para conferir qual pino é qual: plugue enfiado e multímetro em continuidade
(ponta com 1, primeiro anel com 2, corpo com 4).</p>
</div></div></section>''' % promicro())

pag.append('<section class="page"><h2>3. Diagrama da solda: metade esquerda</h2>'
           '<p>Visto por baixo, do lado em que se solda. Cada coluna é um fio ligando um pino de cada switch; cada linha são as pernas dos '
           'diodos emendadas. Onde coluna e linha se cruzam não pode haver contato. <b>A faixa do diodo fica virada para o fio da linha.</b> '
           'Ao lado de cada fio, o furo do Arduino em que ele entra.</p>'
           + solda(True, 'Metade esquerda, vista por baixo', 'polegares à esquerda') + '</section>')
pag.append('<section class="page"><h2>3. Diagrama da solda: metade direita</h2>'
           '<p>Mesma regra e mesmos furos da esquerda, espelhado: a C1 continua sendo a coluna mais perto dos polegares.</p>'
           + solda(False, 'Metade direita, vista por baixo', 'polegares à direita') + '</section>')

pag.append('''<section class="page"><h2>4. Resetar e gravar um firmware novo</h2>
<p>Para gravar, o Arduino precisa entrar no <b>modo de gravação (bootloader)</b>. Ele fica nesse modo só por <b>8 segundos</b>: deixe o
programa de gravação pronto antes. Grave <b>uma metade de cada vez</b>, com o cabo do meio desconectado e o USB só na metade que vai
receber o firmware.</p>
<table><tr><th>Lado</th><th>Atalho</th><th>Quando usar</th></tr>
<tr><td><b>Esquerdo</b></td><td>Segure <b>Esc</b> e toque a tecla do canto de cima, de fora (<b>`</b>), que vira RESET na camada SYS.</td>
<td>Com o teclado funcionando, montado ou só o lado esquerdo no USB.</td></tr>
<tr><td><b>Esquerdo</b></td><td>Segure a tecla <b>`</b> (canto de cima, de fora) <b>enquanto liga o USB</b>.</td><td>Se o atalho de cima não responder.</td></tr>
<tr><td><b>Direito</b></td><td>Segure a tecla <b>Caps</b> (canto de cima, de fora) <b>enquanto liga o USB nele</b>.</td>
<td>Sempre: com o teclado montado, o RESET só reinicia o lado esquerdo, então o direito é gravado sozinho no USB.</td></tr>
<tr><td>Qualquer</td><td>Encoste o furo <b>RST</b> no <b>GND</b> duas vezes seguidas, rápido (uma pinça ou um fio).</td>
<td>Placa nova, sem firmware, ou se nada acima funcionar.</td></tr></table>
<p class="muted">Ligar o USB segurando ` ou Caps também zera as configurações guardadas no teclado, mas não apaga qual lado ele é.</p>

<h3>Gravar com o QMK Toolbox (Windows ou macOS)</h3>
<ol><li>Baixe o QMK Toolbox em <code>github.com/qmk/qmk_toolbox/releases</code>.</li>
<li>Em <b>Local file</b>, abra o <code>.hex</code>. O pronto deste teclado é <code>firmware/hex/mvac_traveler_scratch_mvac.hex</code>.</li>
<li>Em <b>MCU</b>, escolha <code>ATmega32U4</code> e marque <b>Auto-Flash</b>.</li>
<li>Coloque o lado no modo de gravação com a tabela acima. O Toolbox mostra o Arduino aparecendo e grava sozinho.</li>
<li>Repita com o outro lado. O mesmo <code>.hex</code> serve para os dois.</li>
<li>Desligue o USB, ligue o cabo do meio e só então o USB no lado esquerdo.</li></ol>
<div class="box"><p><b>Cada metade sabe de que lado está</b>, porque isso fica guardado na memória do Arduino, e regravar o firmware não
apaga. Só se trocar um Arduino por um novo é preciso gravar o lado: no Toolbox, com a placa no modo de gravação, use
<b>Tools &gt; EEPROM &gt; Set Left Hand</b> (ou <b>Right Hand</b>).</p></div>
<p class="muted">Se o lado direito não responder pelo cabo: confira se os dois lados estão com o mesmo firmware e se o cabo é macho-macho.</p>
</section>''')

pag.append('''<section class="page"><h2>5. Mudar o layout</h2>
<p class="url">%s</p>
<table><tr><th>O quê</th><th>Onde no repositório</th></tr>
<tr><td>Keymap em uso (C)</td><td><code>firmware/qmk/mvac_traveler/keymaps/mvac/keymap.c</code></td></tr>
<tr><td>Pinagem do scratch</td><td><code>firmware/qmk/mvac_traveler/scratch/keyboard.json</code></td></tr>
<tr><td>Firmware pronto</td><td><code>firmware/hex/mvac_traveler_scratch_mvac.hex</code></td></tr>
<tr><td>Teste de teclas e editor de layout</td><td><code>firmware/teste-e-layout.html</code> (abre no navegador)</td></tr>
<tr><td>Documentação do firmware</td><td><code>firmware/README.md</code></td></tr></table>

<h3>Caminho mais fácil</h3>
<ol><li>Abra <code>firmware/teste-e-layout.html</code> no navegador. Ela mostra o teclado de verdade, acende cada tecla apertada e
deixa clicar numa tecla para trocar o que ela faz, camada por camada.</li>
<li>Clique em <b>Exportar keymap.c</b> e substitua o <code>keymaps/mvac/keymap.c</code> (ou crie uma pasta nova em <code>keymaps</code>).</li>
<li>Compile e grave (abaixo).</li></ol>

<h3>Compilar</h3>
<p><b>Com o QMK instalado</b> (QMK MSYS no Windows, <code>qmk setup</code> no macOS ou Linux):</p>
<ol><li>Copie a pasta <code>firmware/qmk/mvac_traveler</code> para <code>qmk_firmware/keyboards/handwired/</code>.</li>
<li>Rode <code>qmk compile -kb handwired/mvac_traveler/scratch -km mvac</code>.</li>
<li>O <code>.hex</code> sai na raiz do <code>qmk_firmware</code>; grave com a página 7.</li></ol>
<p><b>Com Docker</b>, sem instalar o QMK: <code>firmware/compilar.sh scratch</code>, que coloca o resultado em <code>firmware/hex</code>
(precisa de um clone do QMK; detalhes em <code>firmware/README.md</code>).</p>
<div class="box"><p>Teclas do QMK, home row mods, combos e o resto estão em <code>docs.qmk.fm</code>. O keymap usa <code>LT(camada, tecla)</code>
(segurar troca de camada, tocar digita) e <code>LCTL_T(tecla)</code> (segurar vira Ctrl).</p></div>
</section>''' % REPO)

html = '<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>mvac-traveler scratch: guia</title><style>%s</style></head><body>%s</body></html>' % (CSS, ''.join(pag))
open(os.path.join(AQUI, 'guia-scratch.html'), 'w', encoding='utf-8', newline='\n').write(html)
print('ok', len(html))
