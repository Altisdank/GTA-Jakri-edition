# The surroundings of Lund C out of OpenStreetMap: python3 karta/lundc.py <folder with m*.osm> <houses of the game as json> src/lundspar.json
# Everything in the metres of the game (x east, z south). The offset was found by laying the outlines of 26 houses on those already in land.bin.
import xml.etree.ElementTree as ET, math, glob, json, sys
D, HUS, UT = sys.argv[1:4]; N = {}; W = {}
for f in sorted(glob.glob(D + '/m*.osm')):
    for e in ET.parse(f).getroot():
        t = {x.get('k'): x.get('v') for x in e.findall('tag')}
        if e.tag == 'node': N[e.get('id')] = (float(e.get('lat')), float(e.get('lon')))
        elif e.tag == 'way': W[e.get('id')] = ([x.get('ref') for x in e.findall('nd')], t)
OX, OZ, la0, lo0 = 3226.2055, -3695.8993, 55.7081, 13.1870
def P(i): a = N[i]; return [round((a[1] - lo0) * 111320 * math.cos(math.radians(la0)) + OX, 2), round(-(a[0] - la0) * 110574 * 1.0068 + OZ, 2)]
way = {k: ([P(i) for i in n if i in N], t) for k, (n, t) in W.items()}
c = lambda q: (sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q))
def poly(k): q = way[k][0]; return q[:-1] if q[0] == q[-1] else q
near = lambda q, z0=-430, z1=520, x=230: any(abs(p[0] - OX) < x and z0 < p[1] - OZ < z1 for p in q)
out = {'rail': [], 'tram': [], 'plat': {}, 'mitt': {}, 'tak': [], 'hall': [], 'hus': {}, 'skip': [], 'f': {}}
for k, (q, t) in way.items():
    if t.get('railway') == 'rail' and near(q): out['rail'].append(q)
    if t.get('railway') == 'tram' and near(q, x=420): out['tram'].append(q)
    if t.get('highway') == 'platform' and near(q, x=140) and len(q) > 3 and q[0] == q[-1]: out['hall'].append(q[:-1])
    if t.get('railway') == 'platform' and t.get('ref') in ('A', 'B'): out['hall'].append(q[:-1])
for n, k in {'1': '88274810', '2': '157599623', '3': '88279873', '4': '157599625', '5': '88260905', '6': '88260911'}.items(): out['plat'][n] = poly(k)
def span(q, z): x = [a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) for a, b in zip(q, q[1:] + q[:1]) if (a[1] <= z) != (b[1] <= z)]; return x
for n, g in {'1': '1', '23': '23', '45': '45', '6': '6'}.items():
    o = []
    for z in range(-84, 304, 6):
        x = [v for m in g for v in span(out['plat'][m], z + OZ + .013)]
        if x: o.append([round(min(x), 2), round(max(x), 2), round(z + OZ, 2)])
    out['mitt'][n] = o
for k in ['334180482', '334180484', '334180485', '334180475', '334180477', '334180500']: out['tak'].append(poly(k))
G = json.load(open(HUS)); L = [(G['NR'] + i, c(p), k) for i, k, p in G['PO']] + [(i, (x, z), k) for i, x, z, l, d, a, k in G['B']]
def find(k, r=2.5): m = c(poly(k)); b = min(L, key=lambda l: math.dist(l[1], m)); return b[0] if math.dist(b[1], m) < r else None
OWN = {'ratt': '454264026', 'kristall': '177916042', 'vast12': '87900442', 'vast14': '87900444', 'vast': '97574148', 'gods': '540759431', 'rese': '540759429', 'tull': '39440938', 'kyrka': '88251559', 'nergang': '97559711', 'glashus': '97562111'}
for k, (q, t) in way.items():
    if t.get('name') == 'Grand Hotel' and 'building' in t: OWN['grand'] = k
for n, k in OWN.items():
    i = find(k, 6); out['hus'][n] = poly(k); print(n, k, i, way[k][1].get('building:levels'))
    if i is not None: out['skip'].append(i)
# whatever stands on the platforms or hangs over them is built by lundspar.js and must not be a house in the way
out['bort'] = [l[0] for l in L if -92 < l[1][0] - OX < -8 and -90 < l[1][1] - OZ < 304 and l[0] not in out['skip'] and any((abs(v[0] - l[1][0]) + abs(v[1] - l[1][1])) < 9 for k, (q, t) in way.items() if 'building' in t and (t['building'] in ('roof', 'bridge', 'elevator', 'train_station') or t.get('public_transport') == 'station' or t.get('building:levels') == '1' and t.get('nohousenumber') or k in ('334190493', '334180490', '334190498', '334190499')) for v in [c(q)])]; print('bort', len(out['bort']))
n = 0
for k, (q, t) in way.items():
    if 'building' in t and t.get('building:levels', '').isdigit() and len(q) > 3 and near(q, -430, 760, 330):
        i = find(k)
        if i is not None and i not in out['skip']:
            old = next(l[2] for l in L if l[0] == i); f = min(15, int(t['building:levels']) + int(t.get('roof:levels', '0') if t.get('roof:levels', '0').isdigit() else 0))
            if old & 15 != f: out['f'][i] = f; n += 1
out['f'][str(find('117617931'))] = 2; print('våningar rättade', n, 'spår', len(out['rail']), 'tak', len(out['tak']), 'hållplatser', len(out['hall'])); json.dump(out, open(UT, 'w'), separators=(',', ':'))
