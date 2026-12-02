# Moldura impressa da tela (versao wood): segura a tela por baixo e entra por cima da case, rente com a madeira.
# Mesma peca para os dois lados (no direito ela entra girada 180 graus).
# Origem = a da tela (centro da placa, z=0 = face de cima da placa, furos em -X, flat em +X).
import json, math, sys
ROOT = sys.argv[1]
def C(cmd, **p): return {"command": cmd, "params": p}
def rrect(cx, cy, hx, hy, r):
    L = lambda a, b: ['0', 'LINE', '8', '0', '10', repr(a[0]), '20', repr(a[1]), '11', repr(b[0]), '21', repr(b[1])]
    A = lambda c, a0, a1: ['0', 'ARC', '8', '0', '10', repr(c[0]), '20', repr(c[1]), '40', repr(r), '50', repr(a0), '51', repr(a1)]
    x0, x1, y0, y1 = cx - hx, cx + hx, cy - hy, cy + hy
    o = ['0', 'SECTION', '2', 'ENTITIES']
    o += L((x0 + r, y0), (x1 - r, y0)) + A((x1 - r, y0 + r), 270.0, 0.0) + L((x1, y0 + r), (x1, y1 - r)) + A((x1 - r, y1 - r), 0.0, 90.0)
    o += L((x1 - r, y1), (x0 + r, y1)) + A((x0 + r, y1 - r), 90.0, 180.0) + L((x0, y1 - r), (x0, y0 + r)) + A((x0 + r, y0 + r), 180.0, 270.0)
    return '\n'.join(o + ['0', 'ENDSEC', '0', 'EOF', ''])
PX0, PX1, HY = -18.8, 18.9, 7.2          # alojamento da placa (36.4 + folgas) e meia largura (vidro 14 + 0.2 por lado)
GX = -15.1                               # parede que posiciona o vidro (lado dos furos)
WALL, LIP = 1.2, 1.2                     # parede em volta do alojamento e aba que apoia na madeira
SKIN, STEP, FL_T, BODY_H = 0.8, 1.0, 1.5, 3.8
CXB = (PX0 + PX1)/2
BX, BY = (PX1 - PX0)/2 + WALL, HY + WALL          # meio corpo
FX, FY = BX + LIP, BY + LIP                       # meia aba
ZTOP = STEP + SKIN                                # 1.8 acima da placa = topo da madeira
AAX, AAH, AAV = -0.73, 25.28/2 + 0.4, 10.744/2 + 0.4
c = [C('sketch.create', plane='XY', offset=ZTOP - FL_T, name='EsbocoAba'), C('sketch.insert_dxf', text=rrect(CXB, 0, FX, FY, 6.0), fixed=True, tolerance=0.001), C('sketch.finish'),
     C('solid.extrude', sketch='EsbocoAba', profiles=[{"point": [CXB, 0]}], distance=FL_T, operation='new', name='Aba', body_name='Moldura'),
     C('sketch.create', plane='XY', offset=ZTOP - BODY_H, name='EsbocoCorpo'), C('sketch.insert_dxf', text=rrect(CXB, 0, BX, BY, 2.5), fixed=True, tolerance=0.001), C('sketch.finish'),
     C('solid.extrude', sketch='EsbocoCorpo', profiles=[{"point": [CXB, 0]}], distance=BODY_H, operation='join', targets=['Moldura'], name='Corpo')]
def box(name, x0, x1, y0, y1, z0, z1):
    c.append(C('solid.box', length=round(x1 - x0, 4), width=round(y1 - y0, 4), height=round(z1 - z0, 4), corner=[round(x0, 4), round(y0, 4), z0], operation='cut', targets=['Moldura'], name=name))
box('AlojamentoPlaca', PX0, PX1, -HY, HY, ZTOP - BODY_H - 0.5, 0.0)
box('AssentoVidro', GX, PX1, -HY, HY, 0.0, STEP)
box('Janela', AAX - AAH, AAX + AAH, -AAV, AAV, STEP, ZTOP + 0.5)
c.append(C('solid.chamfer', edges=[[AAX, -AAV, ZTOP], [AAX, AAV, ZTOP], [AAX - AAH, 0, ZTOP], [AAX + AAH, 0, ZTOP]], distance=0.4, tangent_chain=False, body='Moldura', name='ChanfroJanela'))
c.append(C('appearance.assign', bodies=['Moldura'], color='#1c1c1f'))
c.append(C('save', path=(ROOT + '/wood-wireless/mvac-traveler-v3-wood-wireless-display-bezel.sc').replace('/', chr(92))))
json.dump({"commands": c}, open(ROOT + '/gen/bezel.json', 'w'))
aba = (4*FX*FY - (4 - math.pi)*36)*FL_T
corpo = (4*BX*BY - (4 - math.pi)*6.25)*(BODY_H - FL_T)
cuts = (PX1 - PX0)*2*HY*(BODY_H - ZTOP) + (PX1 - GX)*2*HY*STEP + 4*AAH*AAV*SKIN + 0.16*(2*AAH + 2*AAV) + 4*0.064/3
print(len(c), 'steps; volume ~', round(aba + corpo - cuts, 2), '; aba', 2*FX, 'x', 2*FY, '; corpo', 2*BX, 'x', 2*BY, '; centro x', CXB)
