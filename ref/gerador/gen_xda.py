# Keycaps XDA (perfil uniforme) para haste MX: 1u (18 x 18) e 1.25u (22.8 x 18), altura 9.1, topo 3.5 menor.
# Origem: centro da base do keycap (z=0 = borda de baixo). Lado comprido em X.
import json, math, sys
ROOT = sys.argv[1]
def C(cmd, **p): return {"command": cmd, "params": p}
def dxf(polys):
    o = ['0', 'SECTION', '2', 'ENTITIES']
    for pts in polys:
        for a, b in zip(pts, pts[1:] + pts[:1]):
            o += ['0', 'LINE', '8', '0', '10', repr(a[0]), '20', repr(a[1]), '11', repr(b[0]), '21', repr(b[1])]
    return '\n'.join(o + ['0', 'ENDSEC', '0', 'EOF', ''])
H, D, TAPER, WALL = 9.1, 18.0, 1.75, 1.5
ZI = H - WALL                       # teto interno
SI = (TAPER/H)                      # inclinacao externa por mm de altura
def make(name, W):
    c = []
    hx, hy = W/2, D/2
    # casca externa: perfil frontal extrudado em Y + rampas N/S
    prof = [(-hx, 0), (hx, 0), (hx - TAPER, H), (-hx + TAPER, H)]
    c += [C('sketch.create', plane={"origin": [0, hy, 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}, name='PerfilExterno'),
          C('sketch.insert_dxf', text=dxf([prof]), fixed=True, tolerance=0.001), C('sketch.finish'),
          C('solid.extrude', sketch='PerfilExterno', profiles=[{"point": [0, 4]}], distance=D, operation='new', name='Casca', body_name='Keycap')]
    def tri(sgn):   # acima da reta (sgn*hy, 0) -> (sgn*(hy - TAPER), H), estendida
        a = (sgn*(hy + 0.1*TAPER), -0.1*H); b = (sgn*(hy - 1.1*TAPER), 1.1*H)
        return [a, b, (a[0], b[1])]
    c += [C('sketch.create', plane={"origin": [-hx - 1, 0, 0], "x_dir": [0, 1, 0], "y_dir": [0, 0, 1]}, name='RampasNS'),
          C('sketch.insert_dxf', text=dxf([tri(-1), tri(1)]), fixed=True, tolerance=0.001), C('sketch.finish'),
          C('solid.extrude', sketch='RampasNS', profiles=[{"point": [-hy + 0.05, H - 0.5]}, {"point": [hy - 0.05, H - 0.5]}], distance=W + 2, operation='cut', targets=['Keycap'], name='RampasCasca')]
    # miolo: prisma central (paredes L/O inclinadas) + cunhas N/S
    ib, it = hx - WALL, hx - WALL - (TAPER/H)*ZI - 0.0   # meia largura interna na base e no teto
    it = hx - TAPER*ZI/H - WALL
    PY = 6.5; PX = hx - 2.5
    inner = [(-ib, -0.5), (ib, -0.5), (ib, 0), (it, ZI), (-it, ZI), (-ib, 0)]
    c += [C('sketch.create', plane={"origin": [0, PY, 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}, name='PerfilInterno'),
          C('sketch.insert_dxf', text=dxf([inner]), fixed=True, tolerance=0.001), C('sketch.finish'),
          C('solid.extrude', sketch='PerfilInterno', profiles=[{"point": [0, 3]}], distance=2*PY, operation='cut', targets=['Keycap'], name='Miolo')]
    jb, jt = hy - WALL, hy - TAPER*ZI/H - WALL
    k = (jb - jt)/ZI; zt = (jb - PY)/k           # altura onde a parede interna N/S chega em PY
    def wedge(sgn): return [(sgn*PY, -0.5), (sgn*jb, -0.5), (sgn*jb, 0), (sgn*PY, zt)]
    c += [C('sketch.create', plane={"origin": [-PX, 0, 0], "x_dir": [0, 1, 0], "y_dir": [0, 0, 1]}, name='CunhasNS'),
          C('sketch.insert_dxf', text=dxf([wedge(-1), wedge(1)]), fixed=True, tolerance=0.001), C('sketch.finish'),
          C('solid.extrude', sketch='CunhasNS', profiles=[{"point": [-PY - 0.2, 0.5]}, {"point": [PY + 0.2, 0.5]}], distance=2*PX, operation='cut', targets=['Keycap'], name='MioloCunhas')]
    # coluna do encaixe MX
    c.append(C('solid.cylinder', diameter=5.5, height=ZI - 0.2 + 0.3, base=[0, 0, 0.2], operation='join', targets=['Keycap'], name='ColunaEncaixe'))
    c.append(C('solid.box', length=4.1, width=1.4, height=3.9, corner=[-2.05, -0.7, -0.3], operation='cut', targets=['Keycap'], name='RasgoLO'))
    c.append(C('solid.box', length=1.2, width=4.1, height=3.9, corner=[-0.6, -2.05, -0.3], operation='cut', targets=['Keycap'], name='RasgoNS'))
    c.append(C('appearance.assign', bodies=['Keycap'], color='#26262a'))
    c.append(C('save', path=(ROOT + '/components/%s.sc' % name).replace('/', chr(92))))
    json.dump({"commands": c}, open(ROOT + '/gen/%s.json' % name, 'w'))
    At, Ab = (W - 2*TAPER)*(D - 2*TAPER), W*D
    outer = H/3*(Ab + At + math.sqrt(Ab*At))
    miolo = (2*ib + 2*it)/2*ZI*2*PY
    cunha = 2*(0.5*(jb - PY)*zt)*2*PX
    col = math.pi*2.75**2*(ZI - 0.2)
    rasgo = (4.1*1.4 + 1.2*4.1 - 1.2*1.4)*(3.6 - 0.2)
    print(name, len(c), 'steps; volume ~', round(outer - miolo - cunha + col - rasgo, 2))
make('xda-1u', 18.0)
make('xda-1.25u', 22.8)
