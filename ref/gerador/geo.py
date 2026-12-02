import sys, math, json
exec(open('dxf_loops.py').read().split("path = sys.argv[1]")[0])
SW = "dxf/"   # contorno do primeiro mvac-traveler, copiado de Downloads/SW-Projects em 2026-12-02; rodar com a pasta ref/gerador como atual

def comps(ents):
    segs = [e for e in ents if e['type'] in ('LINE', 'ARC')]
    adj = defaultdict(list)
    for i, e in enumerate(segs):
        a, b = endpoints(e); adj[key(a)].append(i); adj[key(b)].append(i)
    seen = set(); out = []
    for i in range(len(segs)):
        if i in seen: continue
        st = [i]; comp = []
        while st:
            j = st.pop()
            if j in seen: continue
            seen.add(j); comp.append(j)
            a, b = endpoints(segs[j])
            for k in (key(a), key(b)): st.extend(adj[k])
        out.append([segs[j] for j in comp])
    return out

def polygon(loop, n=400):
    """ordered polygon of a closed loop of LINE/ARC"""
    rem = list(loop); cur = rem.pop(0)
    a, b = endpoints(cur)
    def pts(e, fwd):
        if e['type'] == 'LINE':
            p = [endpoints(e)[0], endpoints(e)[1]]
        else:
            s, t = e['50'], e['51']
            if t < s: t += 360
            p = [(e['10'] + e['40']*math.cos(math.radians(s+(t-s)*q/n)), e['20'] + e['40']*math.sin(math.radians(s+(t-s)*q/n))) for q in range(n+1)]
        return p if fwd else p[::-1]
    poly = pts(cur, True); end = b
    while rem:
        for i, e in enumerate(rem):
            ea, eb = endpoints(e)
            if key(ea) == key(end): poly += pts(e, True)[1:]; end = eb; rem.pop(i); break
            if key(eb) == key(end): poly += pts(e, False)[1:]; end = ea; rem.pop(i); break
        else:
            raise SystemExit('open loop')
    return poly

def area(poly):
    return abs(sum(poly[i][0]*poly[(i+1) % len(poly)][1] - poly[(i+1) % len(poly)][0]*poly[i][1] for i in range(len(poly)))) / 2

def inside(p, poly):
    c = False
    for i in range(len(poly)):
        a, b = poly[i], poly[(i+1) % len(poly)]
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < a[0] + (p[1]-a[1])*(b[0]-a[0])/(b[1]-a[1]): c = not c
    return c

def dist(p, poly):
    m = 1e9
    for i in range(len(poly)):
        a, b = poly[i], poly[(i+1) % len(poly)]
        dx, dy = b[0]-a[0], b[1]-a[1]; L = dx*dx+dy*dy
        t = 0 if L == 0 else max(0, min(1, ((p[0]-a[0])*dx + (p[1]-a[1])*dy)/L))
        m = min(m, math.hypot(p[0]-a[0]-t*dx, p[1]-a[1]-t*dy))
    return m

top = read_entities(SW + 'mvac-traveler-v1-wooden-grid.DXF')
down = read_entities(SW + 'mvac-traveler-v1-wooden-grid-down.DXF')
def big(ents):
    cs = comps(ents); r = []
    for c in cs:
        pts = [p for e in c for p in endpoints(e)]
        w = max(p[0] for p in pts) - min(p[0] for p in pts)
        if w > 100: r.append((w, c))
    return [c for w, c in sorted(r, key=lambda x: -x[0])]
outer = big(top)[0]
d_outer, d_mid, d_in = big(down)
P0 = polygon(outer); P1 = [(-x, y) for x, y in polygon(d_mid)]; P2 = [(-x, y) for x, y in polygon(d_in)]
A0, A1, A2 = area(P0), area(P1), area(P2)
print('areas outer/mid/inner', round(A0, 3), round(A1, 3), round(A2, 3), 'down outer', round(area(polygon(d_outer)), 3))
xs = [p[0] for p in P0]; ys = [p[1] for p in P0]
print('outer bbox', round(min(xs), 3), round(min(ys), 3), round(max(xs), 3), round(max(ys), 3))

# keys
circ = [e for e in top if e['type'] == 'CIRCLE']
centres = sorted([(c['10'], c['20']) for c in circ if round(c['40'], 3) == 1.891])
grid = centres[:24]; thumbs = centres[24:]
FOOT = [(0, 0, 1.891), (-5.5, 0, 0.892), (5.5, 0, 0.892), (0, 5.99, 1.492), (5.0, 3.79, 1.492)]
ang = math.radians(-15)
def rot(x, y, a): return (x*math.cos(a) - y*math.sin(a), x*math.sin(a) + y*math.cos(a))
worst = 1e9; worstp = 1e9
for c in centres:
    a = ang if c in thumbs else 0
    for fx, fy, r in FOOT:
        dx, dy = rot(fx, fy, a); p = (c[0]+dx, c[1]+dy)
        assert inside(p, P2), ('hole outside cavity', c, p)
        worst = min(worst, dist(p, P2) - r)
    for sx in (-6.9, 6.9):
        for sy in (-6.9, 6.9):
            dx, dy = rot(sx, sy, a); p = (c[0]+dx, c[1]+dy)
            worstp = min(worstp, (dist(p, P0)))
            if not inside(p, P2): print('pocket corner outside cavity', c, round(dist(p, P2), 3))
print('min hole-edge to cavity wall', round(worst, 3), ' min pocket corner to outer edge', round(worstp, 3))
# check thumb hole positions against DXF
for c in thumbs:
    print('thumb', c, [(round(e['10']-c[0], 3), round(e['20']-c[1], 3), round(e['40'], 3)) for e in circ if 0 < math.hypot(e['10']-c[0], e['20']-c[1]) < 8], 'calc', [tuple(round(v, 3) for v in rot(fx, fy, ang)) for fx, fy, r in FOOT[1:]])
# top-pin arc centre (blue) near first grid key
arcs = [e for e in top if e['type'] == 'ARC' and round(e['40'], 3) == 1.492]
c = grid[0]; print('pin1 arc centre rel', [(round(a['10']-c[0], 3), round(a['20']-c[1], 3)) for a in arcs if math.hypot(a['10']-c[0], a['20']-c[1]) < 9])
# write DXF of the outer loop
def dxf(ents):
    o = ['0', 'SECTION', '2', 'ENTITIES']
    for e in ents:
        if e['type'] == 'LINE': o += ['0', 'LINE', '8', '0', '10', repr(e['10']), '20', repr(e['20']), '11', repr(e['11']), '21', repr(e['21'])]
        else: o += ['0', 'ARC', '8', '0', '10', repr(e['10']), '20', repr(e['20']), '40', repr(e['40']), '50', repr(e['50']), '51', repr(e['51'])]
    return '\n'.join(o + ['0', 'ENDSEC', '0', 'EOF', ''])
open('outline.dxf', 'w').write(dxf(outer))
print('outline entities', len(outer), 'lines', sum(e['type'] == 'LINE' for e in outer))
for e in outer: print(e['type'], [round(e[k], 3) for k in ('10', '20', '11', '21', '40', '50', '51') if k in e])
json.dump({'A0': A0, 'A1': A1, 'A2': A2, 'grid': grid, 'thumbs': thumbs, 'P2': P2[::40]}, open('geo.json', 'w'))
