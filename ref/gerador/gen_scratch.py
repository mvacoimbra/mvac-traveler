# SCRATCH: gerador do primeiro modelo impresso (2026-11-25), guardado como estava. O atual e o gen_wired.py.
# Grava em <ROOT>/printed-wired: use um ROOT separado para nao sobrescrever o modelo atual.
# Versao impressa em 3D, com fio: switches Cherry MX (placa integrada), Arduino Pro Micro USB-C, jack TRRS,
# sem bateria, sem tela, sem hot-swap (handwired), keycaps XDA.  uso: python gen_wired.py <left|right> <ROOT>
import io, contextlib, json, math, os, sys
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    exec(open('mk_outline.py').read().split("ents = outer")[0])
side = sys.argv[1]; s = 1 if side == 'left' else -1
ROOT = sys.argv[2].replace(chr(92), '/').rstrip('/') + '/'
BS = chr(92)
def W(p): return (ROOT + p).replace('/', BS)
VAR = 'printed-wired'
PRE = '%s/%s/mvac-traveler-v3-%s-%s-' % (VAR, side, VAR, side)
def rd(e):
    e = dict(e)
    for k in ('10', '20', '11', '21', '40', '50', '51'):
        if k in e: e[k] = round(e[k], 6)
    return e
L_outer = [rd(e) for e in (outer if s == 1 else [mirror(e) for e in outer])]
L_inner = [rd(e) for e in ([mirror(e) for e in d_in] if s == 1 else d_in)]
def C(cmd, **p): return {"command": cmd, "params": p}
def X(v): return round(s*v, 4)
HV, PT = 14.0, 4.0                 # altura da case e espessura da placa integrada
CX, CY = 16.5, 55.105              # centro do Pro Micro (USB-C na borda de cima)
JX, JZ = 35.0, 6.3                 # eixo do jack TRRS na parede de cima
ZC = 1.7                           # base da placa do Pro Micro (rebaixo de 0.3 no ressalto de 2)
TOW = [(48.224, 55, 51.724, 55), (15.551, -35.695, 13.71, -38.67), (74.602, -39.218, 77.63, -40.98), (-17, -21.078, -17, -24.578), (-66.126, 31.3, -69.626, 31.3), (-66.126, -6.8, -69.626, -6.8)]
THUMB = [('T1', 44.031, -38.064, -15), ('T2', 60.601, -48.704, 75)]
# ---------------- case ----------------
c = []
PARAMS = (('H', HV), ('plate_t', PT), ('clip_t', 1.5), ('recorte', 14.0), ('pitch', 19.05), ('col1_x', -56.806), ('row1_y', -16.29), ('stag_a', 4.76), ('stag_b', 9.53), ('tower_d', 8), ('pilot_d', 2.5))
for n, v in PARAMS: c.append(C('parameters.add', name=n, expression='%s mm' % v))
c += [C('sketch.create', plane='XY', name='Contorno'), C('sketch.insert_dxf', text=dxf(L_outer + L_inner), fixed=True, tolerance=0.001), C('sketch.finish'),
      C('solid.extrude', sketch='Contorno', profiles=[{"point": [X(-72), 20]}, {"point": [0, 20]}], distance='H', operation='new', name='Bloco', body_name='Bloco'),
      C('solid.extrude', sketch='Contorno', profiles=[{"point": [0, 20]}], distance='H - plate_t', operation='cut', name='Cavidade')]
def cyl(name, d, base, h, op='cut', axis=None):
    p = dict(diameter=d, height=h, base=base, operation=op, targets=['Bloco'], name=name)
    if axis: p['axis'] = axis
    c.append(C('solid.cylinder', **p))
def box(name, x0, x1, y0, y1, z, h):
    xa, xb = sorted((s*x0, s*x1))
    c.append(C('solid.box', length=round(xb-xa, 4), width=round(y1-y0, 4), height=h, corner=[round(xa, 4), round(y0, 4), z], operation='cut', targets=['Bloco'], name=name))
for i, (tx, ty, lx, ly) in enumerate(TOW): cyl('Torre_%d' % (i+1), 'tower_d', [X(tx), ty, 2.2], 'H - plate_t - 2.2 + 0.5', 'join')
for i, (tx, ty, lx, ly) in enumerate(TOW): cyl('Elo_%d' % (i+1), 'tower_d', [X(lx), ly, 2.2], 'H - plate_t - 2.2 + 0.5', 'join')
for i, (tx, ty, lx, ly) in enumerate(TOW): cyl('FuroTorre_%d' % (i+1), 'pilot_d', [X(tx), ty, 1.7], 7.3)
stag = ['', '', ' + stag_a', ' + stag_b', ' + stag_a', '']
def cbox(name, l, w, h, center): c.append(C('solid.box', length=l, width=w, height=h, center=center, operation='cut', targets=['Bloco'], name=name))
for i in range(6):
    xb = 'col1_x' if i == 0 else 'col1_x + %d*pitch' % i
    x = xb if s == 1 else '-(%s)' % xb
    y = 'row1_y' + stag[i]; n = 'C%d' % (i+1)
    names = ['Recorte_' + n, 'EntalheN_' + n, 'EntalheS_' + n, 'FolgaCorpo_' + n]
    cbox(names[0], 'recorte', 'recorte', 'plate_t + 2', [x, y, 'H - plate_t/2'])
    cbox(names[1], 5, 0.6, 'plate_t - clip_t + 1', [x, y + ' + recorte/2 + 0.3', 'H - clip_t - (plate_t - clip_t + 1)/2'])
    cbox(names[2], 5, 0.6, 'plate_t - clip_t + 1', [x, y + ' - recorte/2 - 0.3', 'H - clip_t - (plate_t - clip_t + 1)/2'])
    cbox(names[3], 'recorte + 0.6', 'recorte + 0.6', 1.3, [x, y, 'H - plate_t - 0.65'])
    c.append(C('solid.pattern.rectangular', features=names, dir1=[0, 1, 0], count1=4, spacing1='pitch', name='Linhas_' + n))
for n, cx, cy, fa in THUMB:
    cx = X(cx); fa *= s; a = math.radians(fa)
    pl = {"origin": [cx, cy, 0], "x_dir": [math.cos(a), math.sin(a), 0], "y_dir": [-math.sin(a), math.cos(a), 0]}
    c += [C('sketch.create', plane=pl, offset='H', name='Esboco_' + n),
          C('sketch.draw.dimensioned', command='sketch.rectangle.center', params={"center": [0, 0], "corner": [7.0, 7.0]}, dimensions={"width": "recorte", "height": "recorte"}),
          C('sketch.finish'), C('solid.extrude', sketch='Esboco_' + n, distance='plate_t + 1', direction='negative', operation='cut', name='Recorte_' + n),
          C('sketch.create', plane=pl, offset='H - clip_t', name='EsbocoEntalhe_' + n),
          C('sketch.draw.dimensioned', command='sketch.rectangle.center', params={"center": [0, 0], "corner": [2.5, 7.6]}, dimensions={"width": 5, "height": "recorte + 1.2"}),
          C('sketch.finish'), C('solid.extrude', sketch='EsbocoEntalhe_' + n, distance='plate_t - clip_t + 1', direction='negative', operation='cut', name='Entalhe_' + n)]
box('NichoControlador', CX - 10.9, CX + 10.9, 69.255, 75.255, -0.5, 8.4)
cyl('FuroJack', 8.3, [X(JX), 68, JZ], 8, axis=[0, 1, 0])
cyl('RebaixoJack', 10.8, [X(JX), 71.455, JZ], 4, axis=[0, 1, 0])
box('AlivioPorcaJack', JX - 6, JX + 6, 63.5, 69.455, 'H - plate_t - 0.5', 2.8)
c.append(C('appearance.assign', bodies=['Bloco'], color='#3b3f46'))
c.append(C('save', path=W(PRE + 'case.sc')))
# ---------------- bottom plate ----------------
p = []
for n, v in (('base_t', 2), ('plug_h', 2), ('lid_gap', 0.25), ('mcu_pocket_d', 0.3)): p.append(C('parameters.add', name=n, expression='%s mm' % v))
def pbox(name, x0, x1, y0, y1, z, h, op='cut'):
    xa, xb = sorted((s*x0, s*x1))
    p.append(C('solid.box', length=round(xb-xa, 4), width=round(y1-y0, 4), height=h, corner=[round(xa, 4), round(y0, 4), z], operation=op, targets=['BottomPlate'], name=name))
ZN = 'plug_h - mcu_pocket_d'
p += [C('sketch.create', plane='XY', name='ContornoBase'), C('sketch.insert_dxf', text=dxf(L_outer), fixed=True, tolerance=0.001), C('sketch.finish'),
      C('solid.extrude', sketch='ContornoBase', distance='base_t', direction='negative', operation='new', body_name='BottomPlate', name='Base'),
      C('sketch.create', plane='XY', name='ContornoRessalto'), C('sketch.insert_dxf', text=dxf(L_inner), fixed=True, tolerance=0.001),
      C('sketch.offset', curves=['l1'], distance='lid_gap', side=[0, 20], chain=True), C('sketch.finish'),
      C('solid.extrude', sketch='ContornoRessalto', profiles=[{"point": [0, 20]}], exact_regions=True, distance='plug_h', operation='join', targets=['BottomPlate'], name='Ressalto')]
pbox('RebaixoControlador', CX - 9.4, CX + 9.4, CY - 17.35 - 0.25, 74.2, ZN, 'mcu_pocket_d + 1')
p.append(C('parameters.add', name='calha_d', expression='1.5 mm'))
# calhas sob as duas fileiras de furos da controladora (pontas de solda)
for i, (xa, xb) in enumerate(((CX - 9.4, CX - 6.1), (CX + 6.1, CX + 9.4))): pbox('CalhaPinos%d' % (i+1), xa, xb, CY - 17.6, CY + 13.9, 'plug_h - mcu_pocket_d - calha_d', 'calha_d + 1')
pbox('MolduraUSB', CX - 10.6, CX + 10.6, 68.955, 74.455, 0, 7.6, 'join')
pbox('MolduraInterior', CX - 9.4, CX + 9.4, 68, 73.455, ZN, 5.0)
ZU = round(ZC + 3.08, 4)
p += [C('sketch.create', plane='XZ', offset=73, name='EsbocoUSB'),
      C('sketch.draw.dimensioned', command='sketch.slot.overall', params={"p0": [X(CX - 4.7), -ZU], "p1": [X(CX + 4.7), -ZU], "width": 3.6}, dimensions={"length": 9.4, "width": 3.6}),
      C('sketch.dimension', entities=['origin', 'a1.center'], type='horizontal', value=round(CX + 2.9, 4)), C('sketch.dimension', entities=['origin', 'a1.center'], type='vertical', value=ZU),
      C('sketch.dimension', entities=['origin', 'a2.center'], type='vertical', value=ZU), C('sketch.solve'), C('sketch.finish'),
      C('solid.extrude', sketch='EsbocoUSB', distance=2, operation='cut', targets=['BottomPlate'], name='FuroUSB')]
pbox('AlivioJack', JX - 6.3, JX + 6.3, 60, 70, 0, 'plug_h + 1')
for i, (tx, ty, lx, ly) in enumerate(TOW):
    p.append(C('solid.hole', position=[X(tx), ty, -2], diameter=3.4, type='countersink', cs_diameter=6.4, cs_angle=90, name='FuroParafuso_%d' % (i+1)))
p += [C('appearance.assign', bodies=['BottomPlate'], color='#e8651a'), C('save', path=W(PRE + 'bottom-plate.sc'))]
# ---------------- assembly ----------------
def M(x, y, z, deg):
    a = math.radians(deg); ca, sa = round(math.cos(a), 9), round(math.sin(a), 9)
    return [ca, -sa, 0, round(x, 4), sa, ca, 0, round(y, 4), 0, 0, 1, z]
def ins(f, name, m): return C('component.insert_design', path=W(f), name=name, matrix=m, reuse=True, tolerance=0.0001)
a = [ins(PRE + 'case.sc', 'Case', M(0, 0, 0, 0)), ins(PRE + 'bottom-plate.sc', 'BottomPlate', M(0, 0, 0, 0))]
keys = []
STG = [0, 0, 4.76, 9.53, 4.76, 0]
for i in range(6):
    for r in range(4): keys.append((s*(-56.806 + i*19.05), -16.29 + STG[i] + r*19.05, 0, '1u'))
keys += [(s*44.031, -38.064, -15*s, '1u'), (s*60.601, -48.704, 75*s, '1.25u')]
sw = []; kc = []
ZSW, ZCAP = HV - 5.0, HV + 7.0
for x, y, deg, cap in keys:
    sw.append(ins('components/mx-switch-jwick.sc', 'MX', M(x, y, ZSW, deg)))
    kc.append(ins('components/xda-%s.sc' % cap, 'Keycap' if cap == '1u' else 'KeycapPolegar', M(x, y, ZCAP, deg)))
a += sw + kc
a.append(ins('components/arduino-pro-micro-usbc.sc', 'ProMicro', [0, 1, 0, X(CX), -1, 0, 0, CY, 0, 0, 1, ZC]))
a.append(ins('components/jack-trrs-pj392a.sc', 'Jack', [1, 0, 0, X(JX), 0, 0, -1, 71.455, 0, 1, 0, JZ]))
occ = ['Case:1', 'BottomPlate:1'] + ['MX:%d' % i for i in range(1, 27)] + ['Keycap:%d' % i for i in range(1, 26)] + ['KeycapPolegar:1', 'ProMicro:1', 'Jack:1']
a += [C('joint.rigid_group', occurrences=occ, quiet=True), C('save', path=W(PRE + 'assembly.sc'))]
os.makedirs(ROOT + VAR + '/' + side, exist_ok=True); os.makedirs(ROOT + 'gen', exist_ok=True)
for nm, cmds in (('case', c), ('plate', p), ('assembly', a)):
    json.dump({"commands": cmds}, open(ROOT + 'gen/wired-%s-%s.json' % (side, nm), 'w'))
    print(side, nm, len(cmds), 'steps')
