import io, contextlib, json, math, os, sys
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    exec(open('mk_outline.py').read().split("ents = outer")[0])
side = sys.argv[1]; s = 1 if side == 'left' else -1
ROOT = sys.argv[2].replace(chr(92), '/').rstrip('/') + '/'
BS = chr(92)
def W(p): return (ROOT + p).replace('/', BS)
PRE = 'wood-wireless/%s/mvac-traveler-v3-wood-wireless-%s-' % (side, side)
def rd(e):
    e = dict(e)
    for k in ('10', '20', '11', '21', '40', '50', '51'):
        if k in e: e[k] = round(e[k], 6)
    return e
L_outer = [rd(e) for e in (outer if s == 1 else [mirror(e) for e in outer])]
L_inner = [rd(e) for e in ([mirror(e) for e in d_in] if s == 1 else d_in)]
def C(cmd, **p): return {"command": cmd, "params": p}
def X(v): return round(s*v, 4)
# ---------------- case ----------------
c = []
PARAMS = (('H', 12), ('pocket_w', 13.8), ('pocket_d', 2.2), ('floor_t', 1.6), ('pitch', 19.05), ('d_post', 3.8), ('d_peg', 1.8), ('d_pin', 3), ('bezel_t', 1.5),('col1_x', -56.806), ('row1_y', -16.29), ('stag_a', 4.76), ('stag_b', 9.53), ('bit_d', 2), ('tower_d', 8), ('pilot_d', 2))
for n, v in PARAMS:
    c.append(C('parameters.add', name=n, expression='%s mm' % v))
c += [C('sketch.create', plane='XY', name='Contorno'), C('sketch.insert_dxf', text=dxf(L_outer + L_inner), fixed=True, tolerance=0.001), C('sketch.finish'),
      C('solid.extrude', sketch='Contorno', profiles=[{"point": [X(-72), 20]}, {"point": [0, 20]}], distance='H', operation='new', name='Bloco', body_name='Bloco'),
      C('solid.extrude', sketch='Contorno', profiles=[{"point": [0, 20]}], distance='H - pocket_d - floor_t', operation='cut', name='Cavidade')]
def cyl(name, d, base, h, op='cut'):
    c.append(C('solid.cylinder', diameter=d, height=h, base=base, operation=op, targets=['Bloco'], name=name))
ZH = 'H - pocket_d - floor_t - 1'
FOOT = [('Poste', 0, 0, 'd_post', 'floor_t + 2'), ('PinoE', -5.5, 0, 'd_peg', 'floor_t + 2'), ('PinoD', 5.5, 0, 'd_peg', 'floor_t + 2'), ('Term1', 0, 5.99, 'd_pin', 'floor_t + pocket_d + 2'), ('Term2', 5.0, 3.79, 'd_pin', 'floor_t + 2')]
K = '(pocket_w/2 - bit_d*0.33)'
def add(a, b): return a if b == 0 else '%s %s %s' % (a, '+' if b > 0 else '-', abs(b))
stag = ['', '', ' + stag_a', ' + stag_b', ' + stag_a', '']
for i in range(6):
    xb = 'col1_x' if i == 0 else 'col1_x + %d*pitch' % i
    x = xb if s == 1 else '-(%s)' % xb
    y = 'row1_y' + stag[i]; n = 'C%d' % (i+1); names = ['Rebaixo_' + n]
    c.append(C('solid.box', length='pocket_w', width='pocket_w', height='pocket_d + 1', center=[x, y, 'H - pocket_d/2 + 0.5'], operation='cut', targets=['Bloco'], name=names[0]))
    for fn, dx, dy, d, h in FOOT:
        names.append('%s_%s' % (fn, n)); cyl(names[-1], d, [add(x, dx), add(y, dy), ZH], h)
    j = 0
    for sx in ('-', '+'):
        for sy in ('-', '+'):
            j += 1; names.append('AlivioTecla_%s_%d' % (n, j)); cyl(names[-1], 'bit_d', ['%s %s %s' % (x, sx, K), '%s %s %s' % (y, sy, K), 'H - pocket_d'], 'pocket_d + 1')
    c.append(C('solid.pattern.rectangular', features=names, dir1=[0, 1, 0], count1=4, spacing1='pitch', name='Linhas_' + n))
def rot(x, y, deg):
    a = math.radians(deg); return (x*math.cos(a) - y*math.sin(a), x*math.sin(a) + y*math.cos(a))
THUMB = [('T1', 44.031, -38.064, -15, -15), ('T2', 60.601, -48.704, -15, 75)]
for n, cx, cy, pa, fa in THUMB:
    cx = X(cx); pa *= s; fa *= s
    a = math.radians(pa)
    c += [C('sketch.create', plane={"origin": [cx, cy, 0], "x_dir": [math.cos(a), math.sin(a), 0], "y_dir": [-math.sin(a), math.cos(a), 0]}, offset='H', name='Esboco_' + n),
          C('sketch.draw.dimensioned', command='sketch.rectangle.center', params={"center": [0, 0], "corner": [6.9, 6.9]}, dimensions={"width": "pocket_w", "height": "pocket_w"}),
          C('sketch.finish'), C('solid.extrude', sketch='Esboco_' + n, distance='pocket_d', direction='negative', operation='cut', name='Rebaixo_' + n)]
    for fn, dx, dy, d, h in FOOT:
        px, py = rot(dx, dy, fa); cyl('%s_%s' % (fn, n), d, [round(cx+px, 4), round(cy+py, 4), ZH], h)
    j = 0; k = 6.9 - 0.66
    for sx in (-1, 1):
        for sy in (-1, 1):
            j += 1; px, py = rot(sx*k, sy*k, pa); cyl('AlivioTecla_%s_%d' % (n, j), 'bit_d', [round(cx+px, 4), round(cy+py, 4), 'H - pocket_d'], 'pocket_d + 1')
def box(name, x0, x1, y0, y1, z, h):
    xa, xb = sorted((s*x0, s*x1))
    c.append(C('solid.box', length=round(xb-xa, 4), width=round(y1-y0, 4), height=h, corner=[round(xa, 4), round(y0, 4), z], operation='cut', targets=['Bloco'], name=name))
def rel(prefix, x0, x1, y0, y1, zb, h, corners):
    r = 0.66
    for j, (ix, iy) in enumerate(corners):
        x = (x1 - r) if ix else (x0 + r); y = (y1 - r) if iy else (y0 + r)
        cyl('%s_%d' % (prefix, j+1), 'bit_d', [X(x), round(y, 4), zb], h)
ALL = ((0, 0), (1, 0), (0, 1), (1, 1))
# Tela: vidro Sharp LS011B7DH03 (32 x 14, area ativa 25.28 x 10.744 com centro a 17.73 da borda do flat)
# A tela fica numa moldura impressa (gen_bezel.py) que entra por cima: a case so tem um rebaixo e uma abertura
# de cantos arredondados (raio maior que o da fresa de 2 mm), sem alivios aparentes.
BCX, BCY = -48.35, 59.6            # centro da moldura (lado esquerdo)
def rrect(cx, cy, hx, hy, r):
    x0, x1, y0, y1 = cx - hx, cx + hx, cy - hy, cy + hy
    L = lambda a, b: {'type': 'LINE', '10': a[0], '20': a[1], '11': b[0], '21': b[1]}
    A = lambda c, a0, a1: {'type': 'ARC', '10': c[0], '20': c[1], '40': r, '50': a0, '51': a1}
    return [L((x0 + r, y0), (x1 - r, y0)), A((x1 - r, y0 + r), 270.0, 0.0), L((x1, y0 + r), (x1, y1 - r)), A((x1 - r, y1 - r), 0.0, 90.0),
            L((x1 - r, y1), (x0 + r, y1)), A((x0 + r, y1 - r), 90.0, 180.0), L((x0, y1 - r), (x0, y0 + r)), A((x0 + r, y0 + r), 180.0, 270.0)]
for nm, hx, hy, r, depth in (('RebaixoMolduraTela', 21.45, 9.8, 6.2, 'bezel_t'), ('AberturaMolduraTela', 20.25, 8.6, 2.7, 'pocket_d + floor_t + 0.2')):
    c += [C('sketch.create', plane='XY', offset='H', name='Esboco' + nm), C('sketch.insert_dxf', text=dxf([rd(e) for e in rrect(X(BCX), BCY, hx, hy, r)]), fixed=True, tolerance=0.001), C('sketch.finish'),
          C('solid.extrude', sketch='Esboco' + nm, profiles=[{"point": [X(BCX), BCY]}], distance=depth, direction='negative', operation='cut', targets=['Bloco'], name=nm)]
box('NichoControlador', 11.1, 32.9, 69.255, 75.255, -0.5, 6.8)
TOW = [(48.224, 55, 51.724, 55), (15.551, -35.695, 13.71, -38.67), (74.602, -39.218, 77.63, -40.98), (-17, -21.078, -17, -24.578), (-66.126, 31.3, -69.626, 31.3), (-66.126, -6.8, -69.626, -6.8)]
for i, (tx, ty, lx, ly) in enumerate(TOW): cyl('Torre_%d' % (i+1), 'tower_d', [X(tx), ty, 2.2], 6.5, 'join')
for i, (tx, ty, lx, ly) in enumerate(TOW): cyl('Elo_%d' % (i+1), 'tower_d', [X(lx), ly, 2.2], 6.5, 'join')
for i, (tx, ty, lx, ly) in enumerate(TOW): cyl('FuroTorre_%d' % (i+1), 'pilot_d', [X(tx), ty, 1.7], 7.3)
c.append(C('save', path=W(PRE + 'case.sc')))
# ---------------- plate ----------------
p = []
for n, v in (('base_t', 2), ('plug_h', 2), ('lid_gap', 0.5), ('nano_pocket_d', 0.3)): p.append(C('parameters.add', name=n, expression='%s mm' % v))
def pbox(name, x0, x1, y0, y1, z, h, op='cut'):
    xa, xb = sorted((s*x0, s*x1))
    p.append(C('solid.box', length=round(xb-xa, 4), width=round(y1-y0, 4), height=h, corner=[round(xa, 4), y0, z], operation=op, targets=['BottomPlate'], name=name))
ZN = 'plug_h - nano_pocket_d'
p += [C('sketch.create', plane='XY', name='ContornoBase'), C('sketch.insert_dxf', text=dxf(L_outer), fixed=True, tolerance=0.001), C('sketch.finish'),
      C('solid.extrude', sketch='ContornoBase', distance='base_t', direction='negative', operation='new', body_name='BottomPlate', name='Base'),
      C('sketch.create', plane='XY', name='ContornoRessalto'), C('sketch.insert_dxf', text=dxf(L_inner), fixed=True, tolerance=0.001),
      C('sketch.offset', curves=['l1'], distance='lid_gap', side=[0, 20], chain=True), C('sketch.finish'),
      C('solid.extrude', sketch='ContornoRessalto', profiles=[{"point": [0, 20]}], exact_regions=True, distance='plug_h', operation='join', targets=['BottomPlate'], name='Ressalto')]
pbox('RebaixoBateria', -43.4, 10.6, 32.4, 67.4, 0, 'plug_h + 1')
pbox('RebaixoControlador', 12.6, 31.4, 39.455, 74.2, ZN, 'nano_pocket_d + 1')
for i, (bx, by) in enumerate(((-43.4, 32.4), (10.6, 32.4), (-43.4, 67.4), (10.6, 67.4))):
    p.append(C('solid.cylinder', diameter=2, height='plug_h + 1', base=[X(bx), by, 0], operation='cut', targets=['BottomPlate'], name='AlivioBat%d' % (i+1)))
for n, v in (('calha_d', 1.5),): p.append(C('parameters.add', name=n, expression='%s mm' % v))
# calhas sob as duas fileiras de furos da controladora (pontas de solda): 3.3 de largura, do fundo do rebaixo ate a parede da moldura do USB (a nice!nano tem 13 furos por fileira, o primeiro a 1.3 mm da ponta do USB)
for i, (xa, xb) in enumerate(((12.6, 15.9), (28.1, 31.4))): pbox('CalhaPinos%d' % (i+1), xa, xb, 39.455, 73.455, 'plug_h - nano_pocket_d - calha_d', 'calha_d + 1')
for i, bx in enumerate((12.6, 31.4)):
    p.append(C('solid.cylinder', diameter=2, height='nano_pocket_d + 1', base=[X(bx), 39.455, ZN], operation='cut', targets=['BottomPlate'], name='AlivioNano%d' % (i+1)))
pbox('MolduraUSB', 11.4, 32.6, 68.955, 74.455, 0, 6, 'join')
pbox('MolduraInterior', 12.6, 31.4, 68, 73.455, ZN, 3.5)
p += [C('sketch.create', plane='XZ', offset=73, name='EsbocoUSB'),
      C('sketch.draw.dimensioned', command='sketch.slot.overall', params={"p0": [X(17.3), -3.28], "p1": [X(26.7), -3.28], "width": 3.6}, dimensions={"length": 9.4, "width": 3.6}),
      C('sketch.dimension', entities=['origin', 'a1.center'], type='horizontal', value=24.9), C('sketch.dimension', entities=['origin', 'a1.center'], type='vertical', value=3.28),
      C('sketch.dimension', entities=['origin', 'a2.center'], type='vertical', value=3.28), C('sketch.solve'), C('sketch.finish'),
      C('solid.extrude', sketch='EsbocoUSB', distance=2, operation='cut', targets=['BottomPlate'], name='FuroUSB')]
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
keys += [(s*44.031, -38.064, -15*s, '1u'), (s*60.601, -48.704, 75*s, 'polegar')]
sw = []; so = []; kc = []
for x, y, deg, cap in keys:
    sw.append(ins('components/choc-v1-switch.sc', 'Choc', M(x, y, 9.8, deg)))
    ox, oy = rot(0, 5.99, deg); so.append(ins('components/kailh-choc-hotswap.sc', 'Hotswap', M(x+ox, y+oy, 8.2, deg)))
    kc.append(ins('components/keycap-%s.sc' % cap, 'Keycap' if cap == '1u' else 'KeycapPolegar', M(x, y, 17.8, deg)))
a += sw + so + kc
MT = M(s*-48.30, 59.6, 10.2, 180 if s == 1 else 0)   # tela e moldura usam a mesma origem
a.append(ins('components/nice-view.sc', 'NiceView', MT))
a.append(ins('wood-wireless/mvac-traveler-v3-wood-wireless-display-bezel.sc', 'MolduraTela', MT))
a.append(ins('components/nice-nano-v2.sc', 'NiceNano', [0, 1, 0, X(22), -1, 0, 0, 56.555, 0, 0, 1, 1.7]))
a.append(ins('components/bateria-53x34x4.sc', 'Bateria', M(s*-16.4, 49.9, 0, 0)))
occ = ['Case:1', 'BottomPlate:1'] + ['Choc:%d' % i for i in range(1, 27)] + ['Hotswap:%d' % i for i in range(1, 27)] + ['Keycap:%d' % i for i in range(1, 26)] + ['KeycapPolegar:1', 'NiceView:1', 'MolduraTela:1', 'NiceNano:1', 'Bateria:1']
a += [C('joint.rigid_group', occurrences=occ, quiet=True), C('save', path=W(PRE + 'assembly.sc'))]
os.makedirs(ROOT + 'wood-wireless/' + side, exist_ok=True); os.makedirs(ROOT + 'gen', exist_ok=True)
for nm, cmds in (('case', c), ('plate', p), ('assembly', a)):
    json.dump({"commands": cmds}, open(ROOT + 'gen/%s-%s.json' % (side, nm), 'w'))
    print(side, nm, len(cmds), 'steps')
