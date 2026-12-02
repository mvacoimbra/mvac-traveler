# Variante da moldura da tela com folha de acrilico/acetato por cima, rente com a madeira (versao wood).
# Encaixa no MESMO rebaixo da case: a folha (sheet_t, padrao 1.0) cobre a moldura inteira e a parte impressa
# fica sheet_t mais baixa. A tela desce 0.7 mm em relacao a moldura sem folha.
# Origem igual a da moldura normal (z = 1.8 e o topo da madeira; a aba apoia na madeira em z = 0.3).
import json, math, sys
ROOT = sys.argv[1]
def C(cmd, **p): return {"command": cmd, "params": p}
def W(p): return (ROOT + '/' + p).replace('/', chr(92))
def rrect_ents(cx, cy, hx, hy, r):
    x0, x1, y0, y1 = cx - hx, cx + hx, cy - hy, cy + hy
    L = lambda a, b: ('L', a, b)
    A = lambda c, a0, a1: ('A', c, a0, a1)
    return [L((x0 + r, y0), (x1 - r, y0)), A((x1 - r, y0 + r), 270.0, 0.0), L((x1, y0 + r), (x1, y1 - r)), A((x1 - r, y1 - r), 0.0, 90.0),
            L((x1 - r, y1), (x0 + r, y1)), A((x0 + r, y1 - r), 90.0, 180.0), L((x0, y1 - r), (x0, y0 + r)), A((x0 + r, y0 + r), 180.0, 270.0)], r
def dxf(spec):
    ents, r = spec
    o = ['0', 'SECTION', '2', 'ENTITIES']
    for e in ents:
        if e[0] == 'L': o += ['0', 'LINE', '8', '0', '10', repr(e[1][0]), '20', repr(e[1][1]), '11', repr(e[2][0]), '21', repr(e[2][1])]
        else: o += ['0', 'ARC', '8', '0', '10', repr(e[1][0]), '20', repr(e[1][1]), '40', repr(r), '50', repr(e[2]), '51', repr(e[3])]
    return '\n'.join(o + ['0', 'ENDSEC', '0', 'EOF', ''])
PX0, PX1, HY, GX = -18.8, 18.9, 7.2, -15.1
WALL, LIP = 1.2, 1.2
CXB = (PX0 + PX1)/2
BX, BY = (PX1 - PX0)/2 + WALL, HY + WALL
FX, FY = BX + LIP, BY + LIP
ZTOP, ZLEDGE, ZBOT = 1.8, 0.3, -2.0     # topo da madeira, apoio da aba, fundo do corpo
DROP = 0.7                               # quanto a tela desce
SHEET = 1.0
ZSEAT, ZPCB = ZLEDGE, ZLEDGE - 1.0       # teto do assento do vidro e apoio da placa
AAX, AAH, AAV = -0.73, 25.28/2 + 0.4, 10.744/2 + 0.4
PRE = 'wood-wireless/mvac-traveler-v3-wood-wireless-display-'
# ---- moldura (parte impressa)
c = [C('parameters.add', name='sheet_t', expression='%s mm' % SHEET),
     C('sketch.create', plane='XY', offset=ZLEDGE, name='EsbocoAba'), C('sketch.insert_dxf', text=dxf(rrect_ents(CXB, 0, FX, FY, 6.0)), fixed=True, tolerance=0.001), C('sketch.finish'),
     C('solid.extrude', sketch='EsbocoAba', profiles=[{"point": [CXB, 0]}], distance='1.5 mm - sheet_t', operation='new', name='Aba', body_name='Moldura'),
     C('sketch.create', plane='XY', offset=ZBOT, name='EsbocoCorpo'), C('sketch.insert_dxf', text=dxf(rrect_ents(CXB, 0, BX, BY, 2.5)), fixed=True, tolerance=0.001), C('sketch.finish'),
     C('solid.extrude', sketch='EsbocoCorpo', profiles=[{"point": [CXB, 0]}], distance='3.8 mm - sheet_t', operation='join', targets=['Moldura'], name='Corpo')]
def box(name, x0, x1, y0, y1, z0, z1):
    c.append(C('solid.box', length=round(x1 - x0, 4), width=round(y1 - y0, 4), height=round(z1 - z0, 4), corner=[round(x0, 4), round(y0, 4), z0], operation='cut', targets=['Moldura'], name=name))
box('AlojamentoPlaca', PX0, PX1, -HY, HY, ZBOT - 0.5, ZPCB)
box('AssentoVidro', GX, PX1, -HY, HY, ZPCB, ZSEAT)
box('Janela', AAX - AAH, AAX + AAH, -AAV, AAV, ZSEAT, ZTOP + 0.5)
c += [C('appearance.assign', bodies=['Moldura'], color='#1c1c1f'), C('save', path=W(PRE + 'bezel-acrylic.sc'))]
json.dump({"commands": c}, open(ROOT + '/gen/bezel-acrylic.json', 'w'))
# ---- folha
f = [C('parameters.add', name='sheet_t', expression='%s mm' % SHEET),
     C('sketch.create', plane='XY', offset='1.8 mm - sheet_t', name='EsbocoFolha'), C('sketch.insert_dxf', text=dxf(rrect_ents(CXB, 0, FX, FY, 6.0)), fixed=True, tolerance=0.001), C('sketch.finish'),
     C('solid.extrude', sketch='EsbocoFolha', profiles=[{"point": [CXB, 0]}], distance='sheet_t', operation='new', name='Folha', body_name='Folha'),
     C('appearance.assign', bodies=['Folha'], color='#2a2f36', opacity=0.45), C('save', path=W(PRE + 'acrylic-sheet.sc'))]
json.dump({"commands": f}, open(ROOT + '/gen/acrylic-sheet.json', 'w'))
# ---- conjunto de teste: moldura + folha + tela
I = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0]
def ins(p, name, m): return C('component.insert_design', path=W(p), name=name, matrix=m, reuse=True, tolerance=0.0001)
t = [ins(PRE + 'bezel-acrylic.sc', 'Moldura', I), ins(PRE + 'acrylic-sheet.sc', 'Folha', I),
     ins('components/nice-view.sc', 'Tela', [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, -DROP]),
     C('joint.rigid_group', occurrences=['Moldura:1', 'Folha:1', 'Tela:1'], quiet=True), C('save', path=W(PRE + 'acrylic-test.sc'))]
json.dump({"commands": t}, open(ROOT + '/gen/acrylic-test.json', 'w'))
# ---- DXF 1:1 da folha para cortar (centrado na origem)
open(ROOT + '/' + PRE + 'acrylic-sheet.dxf', 'w').write(dxf(rrect_ents(0, 0, FX, FY, 6.0)))
aba = (4*FX*FY - (4 - math.pi)*36)
corpo = (4*BX*BY - (4 - math.pi)*6.25)
vol = aba*(1.5 - SHEET) + corpo*(ZLEDGE - ZBOT) - (PX1 - PX0)*2*HY*(ZPCB - ZBOT) - (PX1 - GX)*2*HY*(ZSEAT - ZPCB) - 4*AAH*AAV*(ZTOP - SHEET - ZSEAT)
print('moldura ~', round(vol, 3), '; folha ~', round(aba*SHEET, 3), '; folha', 2*FX, 'x', 2*FY, 'R6')
