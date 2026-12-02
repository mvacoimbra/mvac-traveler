# Switch padrao MX (JWICK Full Nylon V2 Black, linear, 5 pinos), pelas cotas do datasheet Cherry MX
# (15.6 flange, 5.0 PCB->topo da placa, 11.6 PCB->topo da carcaca, 3.6 haste acima, 3.3 pinos abaixo, grade 1.27).
# Origem: centro do switch no plano do PCB (z=0 = face de cima do PCB). Terminais ao norte (+Y), LED ao sul.
import json, sys
ROOT = sys.argv[1]
def C(cmd, **p): return {"command": cmd, "params": p}
c = []
def box(name, corner, l, w, h, op='join', tgt=None, body=None):
    p = dict(length=l, width=w, height=h, corner=corner, operation=op, name=name)
    if tgt: p['targets'] = [tgt]
    if body: p['body_name'] = body
    c.append(C('solid.box', **p))
def cyl(name, d, base, h, op='join', tgt=None):
    c.append(C('solid.cylinder', diameter=d, height=h, base=base, operation=op, targets=[tgt], name=name))
def dxf(pts):
    o = ['0', 'SECTION', '2', 'ENTITIES']
    for a, b in zip(pts, pts[1:] + pts[:1]):
        o += ['0', 'LINE', '8', '0', '10', repr(a[0]), '20', repr(a[1]), '11', repr(b[0]), '21', repr(b[1])]
    return '\n'.join(o + ['0', 'ENDSEC', '0', 'EOF', ''])
B = 13.95/2            # corpo inferior (recorte da placa 14 x 14)
F = 15.6/2             # flange
ZB, ZP, ZF, ZT, ZS = 0.25, 5.0, 5.9, 11.6, 15.2   # fundo do corpo (pezinhos), topo da placa, topo do flange, topo da carcaca, topo da haste
# ---- Base (carcaca inferior)
box('BlocoInferior', [-B, -B, ZB], 2*B, 2*B, ZP - ZB, 'new', body='Base')
c.append(C('solid.chamfer', edges=[[0, -B, ZB], [0, B, ZB], [-B, 0, ZB], [B, 0, ZB]], distance=0.6, tangent_chain=False, body='Base', name='ChanfroFundo'))
box('Flange', [-F, -F, ZP], 2*F, 2*F, ZF - ZP, tgt='Base')
cyl('PinoCentral', 4.0, [0, 0, -3.3], 3.3 + ZB, tgt='Base')
c.append(C('solid.chamfer', edges=[[2.0, 0, -3.3]], distance=0.7, body='Base', name='ChanfroPinoCentral'))
for i, sx in enumerate((-1, 1)):
    cyl('PinoGuia%d' % (i+1), 1.7, [sx*5.08, 0, -3.0], 3.0 + ZB, tgt='Base')
    c.append(C('solid.chamfer', edges=[[sx*5.08 + 0.85, 0, -3.0]], distance=0.4, body='Base', name='ChanfroPinoGuia%d' % (i+1)))
k = 0
for sx in (-1, 1):
    for sy in (-1, 1):
        k += 1; cyl('Pe%d' % k, 1.2, [sx*5.6, sy*5.6, 0], ZB, tgt='Base')
HOOKS = [(5.7, 3.7), (5.7, -6.2), (-6.875, 3.7), (-6.875, -6.2)]
for i, (x, y) in enumerate(HOOKS): box('Gancho%d' % (i+1), [x, y, ZF], 1.175, 2.7, 2.1, tgt='Base')
for i, sx in enumerate((-1, 1)):
    cyl('FuroLED%d' % (i+1), 1.0, [sx*1.27, -5.08, -0.5], 7, 'cut', 'Base')
    box('FuroDiodo%d' % (i+1), [sx*3.81 - 0.5, -5.58, -0.5], 1.0, 1.0, 7, 'cut', 'Base')
# ---- Tampa (carcaca superior): perfil frontal extrudado + rampas norte/sul
TX, TS, TN, ZK = 5.2, -3.4, 5.8, 7.0     # meia largura do topo; limites sul/norte do topo; inicio das rampas
prof = [(-B, ZF), (B, ZF), (B, ZK), (TX, ZT), (-TX, ZT), (-B, ZK)]
c += [C('sketch.create', plane={"origin": [0, B, 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}, name='PerfilTampa'),
      C('sketch.insert_dxf', text=dxf(prof), fixed=True, tolerance=0.001), C('sketch.finish'),
      C('solid.extrude', sketch='PerfilTampa', profiles=[{"point": [0, 9]}], distance=2*B, operation='new', name='Tampa', body_name='Tampa')]
def ramp(y0, y1):       # triangulo acima da reta (y0, ZK) -> (y1, ZT), estendido 10 % nas pontas
    dy, dz = y1 - y0, ZT - ZK
    a = (y0 - 0.1*dy, ZK - 0.1*dz); b = (y0 + 1.1*dy, ZK + 1.1*dz)
    return [a, b, (a[0], b[1])]
sul, norte = ramp(-B, TS), ramp(B, TN)
o = ['0', 'SECTION', '2', 'ENTITIES']
txt = dxf(sul).replace('\n0\nENDSEC\n0\nEOF\n', '\n') + dxf(norte).replace('0\nSECTION\n2\nENTITIES\n', '')
c += [C('sketch.create', plane={"origin": [-8, 0, 0], "x_dir": [0, 1, 0], "y_dir": [0, 0, 1]}, name='RampasNS'),
      C('sketch.insert_dxf', text=txt, fixed=True, tolerance=0.001), C('sketch.finish'),
      C('solid.extrude', sketch='RampasNS', profiles=[{"point": [-6.9, 11.0]}, {"point": [6.9, 11.0]}], distance=16, operation='cut', targets=['Tampa'], name='RampasTampa')]
box('AberturaHaste', [-3.7, -2.9, 5.5], 7.4, 5.8, 7, 'cut', 'Tampa')
box('JanelaLED', [-4.5, -6.4, 5.5], 9.0, 2.4, 7, 'cut', 'Tampa')
for i, (x, y) in enumerate([(5.6, 3.5), (5.6, -6.4), (-7.2, 3.5), (-7.2, -6.4)]): box('JanelaGancho%d' % (i+1), [x, y, 5.5], 1.6, 3.1, 7, 'cut', 'Tampa')
# ---- Haste
box('Cursor', [-3.6, -2.8, 7.5], 7.2, 5.6, 3.7, 'new', body='Haste')
box('CruzLO', [-2.0, -0.65, 11.2], 4.0, 1.3, ZS - 11.2, tgt='Haste')
box('CruzNS', [-0.55, -2.0, 11.2], 1.1, 4.0, ZS - 11.2, tgt='Haste')
# ---- Terminais (laminas de cobre) e travas da placa
box('Terminal1', [-3.81 - 0.5, 2.54 - 0.15, -3.3], 1.0, 0.3, 3.3 + ZB, 'new', body='Terminal1')
box('Terminal2', [2.54 - 0.5, 5.08 - 0.15, -3.3], 1.0, 0.3, 3.3 + ZB, 'new', body='Terminal2')
box('TravaN', [-1.85, B, 2.3], 3.7, 0.35, 1.2, 'new', body='Travas')
box('TravaS', [-1.85, -B - 0.35, 2.3], 3.7, 0.35, 1.2, 'new', body='Travas (2)')
for b, col in (('Base', '#161618'), ('Tampa', '#1d1d20'), ('Haste', '#0f0f11'), ('Travas', '#161618'), ('Travas (2)', '#161618'), ('Terminal1', '#c98b4a'), ('Terminal2', '#c98b4a')):
    c.append(C('appearance.assign', bodies=[b], color=col))
c.append(C('save', path=(ROOT + '/components/mx-switch-jwick.sc').replace('/', chr(92))))
json.dump({"commands": c}, open(ROOT + '/gen/mx.json', 'w'))
print(len(c), 'steps')
