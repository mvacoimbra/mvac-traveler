# Assembly com os dois lados da versao printed-wired, um do lado do outro.  uso: python gen_wired_both.py <ROOT>
# Usa as pecas ja geradas por gen_wired.py (printed-wired/left|right) e os componentes; os valores abaixo
# (HV, CX, CY, ZC, JX, JZ) precisam acompanhar os de gen_wired.py.
import json, math, os, sys
ROOT = sys.argv[1].replace(chr(92), '/').rstrip('/') + '/'
def W(p): return (ROOT + p).replace('/', chr(92))
def C(cmd, **p): return {"command": cmd, "params": p}
HV = 14.0
CX, CY, ZC = 16.5, 55.105, 0.5
JX, JZ = 35.0, 6.3
DX = 94.0                          # cada lado e afastado 94 mm do centro (vao de 20 mm entre as cases)
VAR = 'printed-wired'
STG = [0, 0, 4.76, 9.53, 4.76, 0]
ZSW, ZCAP = HV - 5.0, HV + 7.0
def M(x, y, z, deg):
    a = math.radians(deg); ca, sa = round(math.cos(a), 9), round(math.sin(a), 9)
    return [ca, -sa, 0, round(x, 4), sa, ca, 0, round(y, 4), 0, 0, 1, z]
def ins(f, name, m): return C('component.insert_design', path=W(f), name=name, matrix=m, reuse=True, tolerance=0.0001)
parts, sw, kc, etc = [], [], [], []
for side, s, tag in (('left', 1, 'L'), ('right', -1, 'R')):
    ox = -DX*s
    PRE = '%s/%s/mvac-traveler-v3-%s-%s-' % (VAR, side, VAR, side)
    parts += [ins(PRE + 'case.sc', 'Case' + tag, M(ox, 0, 0, 0)), ins(PRE + 'bottom-plate.sc', 'Plate' + tag, M(ox, 0, 0, 0))]
    keys = [(s*(-56.806 + i*19.05), -16.29 + STG[i] + r*19.05, 0, '1u') for i in range(6) for r in range(4)]
    keys += [(s*44.031, -38.064, -15*s, '1u'), (s*60.601, -48.704, 75*s, '1.25u')]
    for x, y, deg, cap in keys:
        sw.append(ins('components/mx-switch-jwick.sc', 'MX', M(ox + x, y, ZSW, deg)))
        kc.append(ins('components/xda-%s.sc' % cap, 'Keycap' if cap == '1u' else 'KeycapPolegar', M(ox + x, y, ZCAP, deg)))
    etc.append(ins('components/arduino-pro-micro-usbc.sc', 'ProMicro', [0, 1, 0, round(ox + s*CX, 4), -1, 0, 0, CY, 0, 0, 1, ZC]))
    etc.append(ins('components/jack-trrs-pj392a.sc', 'Jack', [1, 0, 0, round(ox + s*JX, 4), 0, 0, -1, 71.455, 0, 1, 0, JZ]))
occ = ['CaseL:1', 'PlateL:1', 'CaseR:1', 'PlateR:1'] + ['MX:%d' % i for i in range(1, 53)] + ['Keycap:%d' % i for i in range(1, 51)]
occ += ['KeycapPolegar:1', 'KeycapPolegar:2', 'ProMicro:1', 'ProMicro:2', 'Jack:1', 'Jack:2']
a = parts + sw + kc + etc + [C('joint.rigid_group', occurrences=occ, quiet=True), C('save', path=W(VAR + '/mvac-traveler-v3-printed-wired-assembly.sc'))]
os.makedirs(ROOT + 'gen', exist_ok=True)
json.dump({"commands": a}, open(ROOT + 'gen/wired-both-assembly.json', 'w'))
print('both assembly', len(a), 'steps,', len(occ), 'occurrences')
