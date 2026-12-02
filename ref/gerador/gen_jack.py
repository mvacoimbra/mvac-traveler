# Jack TRRS de painel PJ-392A (3.5 mm, 4 polos), pelo desenho do fabricante (Zhejiang Chuangdu, PJ-392A-4P-AU-S).
# Origem: centro da face de tras do flange (a face que encosta no painel). Eixo do jack = Z.
# O plugue entra por -Z; corpo e pinos ficam em +Z (dentro do gabinete).
import json, math, sys
ROOT = sys.argv[1]
def C(cmd, **p): return {"command": cmd, "params": p}
FL_D, FL_T, CH = 10.2, 3.3, 0.4        # flange
TH_D, TH_L = 7.8, 4.2                  # rosca M8x0.75 (comprimento lido do desenho em escala)
BD_D, BD_L = 7.0, 12.7                 # corpo atras do flange (total 12.7)
BORE, BUSH_D, BUSH_L, DEPTH = 3.6, 6.0, 4.0, 14.5
PIN_W, PIN_T, PIN_L, PIN_LONG = 2.2, 0.25, 3.2, 4.5
NUT_AF, NUT_T = 9.5, 2.0
c = [C('parameters.add', name='painel', expression='2 mm')]
def cyl(name, d, base, h, op, tgt=None, body=None, axis=None):
    p = dict(diameter=d, height=h, base=base, operation=op, name=name)
    if tgt: p['targets'] = [tgt]
    if body: p['body_name'] = body
    if axis: p['axis'] = axis
    c.append(C('solid.cylinder', **p))
cyl('Flange', FL_D, [0, 0, -FL_T], FL_T, 'new', body='Corpo')
c.append(C('solid.chamfer', edges=[[FL_D/2, 0, -FL_T]], distance=CH, body='Corpo', name='ChanfroFlange'))
cyl('Rosca', TH_D, [0, 0, 0], TH_L, 'join', 'Corpo')
cyl('CorpoTraseiro', BD_D, [0, 0, TH_L], BD_L - TH_L, 'join', 'Corpo')
cyl('FuroPlug', BORE, [0, 0, -FL_T - 1], DEPTH + 1, 'cut', 'Corpo')
cyl('AlojamentoBucha', BUSH_D, [0, 0, -FL_T - 1], BUSH_L + 1, 'cut', 'Corpo')
cyl('Bucha', BUSH_D, [0, 0, -FL_T], BUSH_L, 'new', body='Bucha')
cyl('FuroBucha', BORE, [0, 0, -FL_T - 1], BUSH_L + 2, 'cut', 'Bucha')
PINS = [('Pino1', 2.25, 0, 'x', PIN_L), ('Pino2', -2.25, 0, 'x', PIN_L), ('Pino3', 0, 2.5, 'y', PIN_L), ('Pino4', 0, -2.5, 'y', PIN_LONG)]
for n, x, y, ax, L in PINS:
    if ax == 'x':
        c.append(C('solid.box', length=PIN_T, width=PIN_W, height=L, corner=[x - PIN_T/2, -PIN_W/2, BD_L], operation='new', body_name=n, name=n))
        cyl('Olhal' + n[-1], 1.0, [x - 0.5, 0, BD_L + L - 1.1], 1.0, 'cut', n, axis=[1, 0, 0])
    else:
        c.append(C('solid.box', length=PIN_W, width=PIN_T, height=L, corner=[-PIN_W/2, y - PIN_T/2, BD_L], operation='new', body_name=n, name=n))
        cyl('Olhal' + n[-1], 1.0, [0, y - 0.5, BD_L + L - 1.1], 1.0, 'cut', n, axis=[0, 1, 0])
c += [C('sketch.create', plane='XY', offset='painel', name='EsbocoPorca'),
      C('sketch.polygon.circumscribed', center=[0, 0], diameter=NUT_AF, sides=6),
      C('sketch.circle.center', center=[0, 0], radius=4.0), C('sketch.finish'),
      C('solid.extrude', sketch='EsbocoPorca', profiles=[{"point": [4.4, 0]}], distance=NUT_T, operation='new', name='Porca', body_name='Porca')]
for b, col in (('Corpo', '#1c1c1e'), ('Bucha', '#c9a227'), ('Porca', '#c9c9ce'), ('Pino1', '#c0c0c0'), ('Pino2', '#c0c0c0'), ('Pino3', '#c0c0c0'), ('Pino4', '#c0c0c0')):
    c.append(C('appearance.assign', bodies=[b], color=col))
c.append(C('save', path=(ROOT + '/components/jack-trrs-pj392a.sc').replace('/', chr(92))))
json.dump({"commands": c}, open(ROOT + '/gen/jack.json', 'w'))
pi = math.pi
corpo = pi*(FL_D/2)**2*FL_T - 2*pi*(FL_D/2 - CH/3)*CH*CH/2 + pi*(TH_D/2)**2*TH_L + pi*(BD_D/2)**2*(BD_L-TH_L) - pi*(BORE/2)**2*DEPTH - pi*((BUSH_D/2)**2-(BORE/2)**2)*BUSH_L
bucha = pi*((BUSH_D/2)**2-(BORE/2)**2)*BUSH_L
pinos = sum(PIN_W*PIN_T*L - pi*0.25*PIN_T for *_, L in PINS)
porca = (math.sqrt(3)/2*NUT_AF**2 - pi*16)*NUT_T
print(len(c), 'steps; volume', round(corpo+bucha+pinos+porca, 3), 'corpo', round(corpo, 3), 'bucha', round(bucha, 3), 'pinos', round(pinos, 3), 'porca', round(porca, 3))
