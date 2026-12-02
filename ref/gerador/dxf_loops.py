import sys, math, json
from collections import defaultdict

def read_entities(path):
    with open(path, 'r', errors='ignore') as f:
        lines = [l.rstrip('\r\n') for l in f]
    pairs = [(lines[i].strip(), lines[i+1].strip()) for i in range(0, len(lines)-1, 2)]
    ents = []; cur = None; in_ent = False
    for code, val in pairs:
        if code == '2' and val == 'ENTITIES': in_ent = True; continue
        if not in_ent: continue
        if code == '0':
            if cur: ents.append(cur)
            if val == 'ENDSEC': break
            cur = {'type': val}
        elif cur is not None and code in ('10','20','11','21','40','50','51'):
            cur[code] = float(val)
    return ents

def endpoints(e):
    if e['type'] == 'LINE':
        return (e['10'], e['20']), (e['11'], e['21'])
    if e['type'] == 'ARC':
        cx, cy, r = e['10'], e['20'], e['40']
        a, b = math.radians(e['50']), math.radians(e['51'])
        return (cx + r*math.cos(a), cy + r*math.sin(a)), (cx + r*math.cos(b), cy + r*math.sin(b))
    return None

def key(p, tol=0.01):
    return (round(p[0]/tol), round(p[1]/tol))

def loops(ents):
    segs = [e for e in ents if e['type'] in ('LINE', 'ARC')]
    adj = defaultdict(list)
    for i, e in enumerate(segs):
        a, b = endpoints(e)
        adj[key(a)].append(i); adj[key(b)].append(i)
    seen = set(); out = []
    for i in range(len(segs)):
        if i in seen: continue
        stack = [i]; comp = []
        while stack:
            j = stack.pop()
            if j in seen: continue
            seen.add(j); comp.append(j)
            a, b = endpoints(segs[j])
            for k in (key(a), key(b)):
                stack.extend(adj[k])
        pts = []
        for j in comp:
            e = segs[j]; a, b = endpoints(e); pts += [a, b]
            if e['type'] == 'ARC':
                cx, cy, r = e['10'], e['20'], e['40']
                s, t = e['50'], e['51']
                if t < s: t += 360
                n = 8
                for q in range(1, n):
                    ang = math.radians(s + (t-s)*q/n)
                    pts.append((cx + r*math.cos(ang), cy + r*math.sin(ang)))
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        radii = sorted(set(round(segs[j]['40'], 3) for j in comp if segs[j]['type'] == 'ARC'))
        out.append({'n': len(comp), 'lines': sum(segs[j]['type']=='LINE' for j in comp),
                    'arcs': sum(segs[j]['type']=='ARC' for j in comp),
                    'x0': min(xs), 'x1': max(xs), 'y0': min(ys), 'y1': max(ys), 'radii': radii})
    return out

path = sys.argv[1]
ents = read_entities(path)
ls = loops(ents)
ls.sort(key=lambda l: -(l['x1']-l['x0'])*(l['y1']-l['y0']))
print(f"{len(ents)} entities, {len(ls)} loops")
for l in ls:
    w = l['x1']-l['x0']; h = l['y1']-l['y0']
    print(f"w={w:8.3f} h={h:8.3f} cx={(l['x0']+l['x1'])/2:9.3f} cy={(l['y0']+l['y1'])/2:9.3f} lines={l['lines']:3d} arcs={l['arcs']:3d} radii={l['radii']}")
circles = [e for e in ents if e['type'] == 'CIRCLE']
if circles:
    by = defaultdict(int)
    for c in circles: by[round(c['40'], 3)] += 1
    print('circles by radius:', dict(by))
