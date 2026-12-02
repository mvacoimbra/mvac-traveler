exec(open('geo.py').read().split("# keys")[0])
NL = chr(10)
def dxf(ents):
    o = ['0', 'SECTION', '2', 'ENTITIES']
    for e in ents:
        if e['type'] == 'LINE': o += ['0', 'LINE', '8', '0', '10', repr(e['10']), '20', repr(e['20']), '11', repr(e['11']), '21', repr(e['21'])]
        else: o += ['0', 'ARC', '8', '0', '10', repr(e['10']), '20', repr(e['20']), '40', repr(e['40']), '50', repr(e['50']), '51', repr(e['51'])]
    return NL.join(o + ['0', 'ENDSEC', '0', 'EOF', ''])
def mirror(e):
    m = dict(e)
    if e['type'] == 'LINE':
        m['10'] = -e['10']; m['11'] = -e['11']
    else:
        m['10'] = -e['10']; m['50'] = (180 - e['51']) % 360; m['51'] = (180 - e['50']) % 360
    return m
ents = outer + [mirror(e) for e in d_mid] + [mirror(e) for e in d_in]
print(round(area(polygon([mirror(e) for e in d_mid])), 3), round(area(polygon([mirror(e) for e in d_in])), 3), len(ents))
open('outline3.dxf', 'w').write(dxf(ents))   # so quando rodado direto; os geradores param antes desta parte
