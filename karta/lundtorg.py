# The squares by the station in Lund out of OpenStreetMap: python3 karta/lundtorg.py <folder with m*.osm> src/lundtorg.json
# Metres east and south of OX, OZ in src/lundspar.js.
import xml.etree.ElementTree as ET, math, glob, json, sys
D, UT = sys.argv[1:3]; N = {}; NT = {}; W = {}
for f in sorted(glob.glob(D + '/m*.osm')):
    for e in ET.parse(f).getroot():
        t = {x.get('k'): x.get('v') for x in e.findall('tag')}
        if e.tag == 'node': N[e.get('id')] = (round((float(e.get('lon')) - 13.1870) * 111320 * math.cos(math.radians(55.7081)), 1), round(-(float(e.get('lat')) - 55.7081) * 110574 * 1.0068, 1)); NT[e.get('id')] = t
        elif e.tag == 'way': W[e.get('id')] = ([x.get('ref') for x in e.findall('nd')], t)
inne = lambda p: -6 < p[0] < 136 and 225 < p[1] < 526
o = {k: [] for k in ('sett', 'platta', 'gras', 'rabatt', 'vatten', 'hall', 'skydd', 'stall', 'gang', 'trappa', 'hack', 'mur', 'staket', 'trad', 'bank', 'korg', 'konst', 'buss')}
W_ = {'paving_stones': 'p', 'sett': 's', 'cobblestone': 's', 'fine_gravel': 'g', 'gravel': 'g', 'compacted': 'g'}
for k, (n, t) in W.items():
    q = [N[i] for i in n if i in N]
    if len(q) < 2 or sum(map(inne, q)) < len(q) * .5: continue
    ring = q[0] == q[-1] and len(q) > 3; r = q[:-1]; h = t.get('highway'); s = t.get('surface', '')
    if ring:
        if 'area:highway' in t: o['sett' if s == 'sett' else 'platta'].append(r)
        elif t.get('landuse') == 'grass' or t.get('leisure') == 'garden': o['gras'].append(r)
        elif t.get('landuse') == 'flowerbed' or t.get('natural') == 'shrubbery': o['rabatt'].append(r)
        elif t.get('amenity') == 'fountain' or t.get('natural') == 'water': o['vatten'].append(r)
        elif t.get('highway') == 'platform' or t.get('public_transport') == 'platform': o['hall'].append(r)
        elif t.get('amenity') == 'shelter': o['skydd'].append(r)
        elif t.get('amenity') in ('bicycle_parking', 'bicycle_rental'): o['stall'].append(r)
    if t.get('tunnel') or t.get('layer', '0')[0] == '-' or t.get('footway') == 'crossing': continue
    if h == 'steps': o['trappa'].append(q)
    elif h in ('footway', 'path', 'cycleway') and not (ring and t.get('area') == 'yes'): o['gang'].append([W_.get(s, 'a'), 3 if h == 'cycleway' else 2.4, q])
    b = t.get('barrier')
    if b == 'hedge': o['hack'].append(q)
    elif b in ('wall', 'retaining_wall'): o['mur'].append(q)
    elif b == 'fence': o['staket'].append(q)
for k, t in NT.items():
    if not t or not inne(N[k]): continue
    x, z = N[k]; d = t.get('direction', ''); a = float(d) if d.replace('.', '').isdigit() else None
    if t.get('natural') == 'tree': o['trad'].append([x, z])
    elif t.get('amenity') == 'bench': o['bank'].append([x, z, a])
    elif t.get('amenity') == 'waste_basket': o['korg'].append([x, z])
    elif t.get('tourism') == 'artwork': o['konst'].append([x, z, t.get('name', '')])
    elif t.get('highway') == 'bus_stop': o['buss'].append([x, z, t.get('ref', t.get('local_ref', ''))])
json.dump(o, open(UT, 'w'), separators=(',', ':'), ensure_ascii=False)
if __name__ == '__main__': print({k: len(v) for k, v in o.items()})
