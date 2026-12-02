import json, sys
ROOT = sys.argv[1]
def C(cmd, **p): return {"command": cmd, "params": p}
c = []
def box(name, corner, l, w, h, op='new', body=None, tgt=None):
    p = dict(length=l, width=w, height=h, corner=corner, operation=op, name=name)
    if body: p['body_name'] = body
    if tgt: p['targets'] = [tgt]
    c.append(C('solid.box', **p))
E = 3.2            # borda da placa (lado dos furos) ate o vidro  -- estimado por foto
PCB_L, PCB_W, PCB_T = 36.4, 13.9, 1.0   # 36.4 x 13.9 medidos; espessura da placa assumida
ADH = 0.15         # fita entre placa e vidro (assumido)
x0 = -PCB_L/2; gx = x0 + E          # vidro comeca em gx, 32 mm (Sharp LS011B7DH03 fig. 14-1)
box('Placa', [x0, -PCB_W/2, -PCB_T], PCB_L, PCB_W, PCB_T, body='PCB')
box('RecorteFlat', [gx + 32.0, -5.4, -PCB_T - 0.5], 1.7, 10.8, PCB_T + 1, 'cut', tgt='PCB')
c.append(C('solid.cylinder', diameter=1.0, height=PCB_T + 1, base=[x0 + 1.45, -5.08, -PCB_T - 0.5], operation='cut', targets=['PCB'], name='FuroPino1'))
c.append(C('solid.pattern.rectangular', features=['FuroPino1'], dir1=[0, 1, 0], count1=5, spacing1=2.54, name='FurosPinos'))
zt = ADH + 0.115 + 0.25              # topo do vidro TFT (fita + polarizador inferior + TFT)
box('VidroTFT', [gx, -7.0, 0.0], 32.0, 14.0, zt, body='Tela')
box('VidroCF', [gx, -7.0, zt], 29.7, 14.0, 0.15, 'join', tgt='Tela')
box('PolarizadorTopo', [gx + 0.3, -6.7, zt + 0.15], 29.1, 13.4, 0.23, 'join', tgt='Tela')
xe = gx + 32.0
box('FlexVidro', [xe - 2.1, -4.735, zt], 2.1, 9.47, 0.1, body='Flex')
box('FlexDobra', [xe, -4.735, -PCB_T - 0.2], 0.5, 9.47, PCB_T + 0.2 + zt + 0.1, 'join', tgt='Flex')
box('FlexVerso', [xe - 3.0, -4.735, -PCB_T - 0.2], 3.5, 9.47, 0.2, 'join', tgt='Flex')
box('FlexPonta', [xe - 5.5, -2.75, -PCB_T - 0.3], 2.5, 5.5, 0.3, 'join', tgt='Flex')
box('ConectorFPC', [xe - 9.0, -3.6, -PCB_T - 1.3], 3.5, 7.2, 1.3, body='Conector')
box('Regulador', [x0 + 5.0, -2.0, -PCB_T - 1.0], 1.4, 3.0, 1.0, body='SMD1')
box('Capacitor1', [x0 + 11.7, 0.6, -PCB_T - 0.85], 2.0, 1.25, 0.85, body='SMD2')
box('Capacitor2', [x0 + 11.7, -1.9, -PCB_T - 0.85], 2.0, 1.25, 0.85, body='SMD3')
box('Passivo1', [x0 + 7.7, -0.9, -PCB_T - 0.5], 1.0, 0.5, 0.5, body='SMD4')
box('Passivo2', [x0 + 16.7, -0.6, -PCB_T - 0.5], 1.0, 0.5, 0.5, body='SMD5')
box('Passivo3', [x0 + 14.2, -4.5, -PCB_T - 0.5], 1.0, 0.5, 0.5, body='SMD6')
for b, col in (('PCB', '#1b1b1f'), ('Tela', '#3a3d40'), ('Flex', '#b8860b'), ('Conector', '#e6e2d6')):
    c.append(C('appearance.assign', bodies=[b], color=col))
c.append(C('save', path=(ROOT + '/components/nice-view.sc').replace('/', chr(92))))
json.dump({"commands": c}, open(ROOT + '/gen/nice-view.json', 'w'))
print(len(c), 'steps')
