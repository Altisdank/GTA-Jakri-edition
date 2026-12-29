# The raw picture stays out of the repository.
# python3 bilkupe.py <picture> <out.webp> [gammal|740|epa] : 740 = from the same picture as gammal only the magazine on the back seat, a small picture of its own (tidning.webp); its place in the sheet is TIDN in forarplats.js.  one sheet (doors, seats, floor, roof on green) becomes the parts forarplats.js puts round the driver.
# Every part is pulled out to a full rectangle; how wide it was, row by row, and where the window of the back door sits are printed for the tables KUPE and EGEN.
import sys
import numpy as np
from PIL import Image, ImageDraw
m = Image.open(sys.argv[1]).convert('RGB'); assert m.size == (2000, 1327), m.size
a = np.asarray(m).astype(float); r, g, b = a[..., 0], a[..., 1], a[..., 2]
kind = sys.argv[3] if len(sys.argv) > 3 else ''
if kind == 'gammal':   # a magazine lies on the back seat: cloth from beside it, then from the other half of the seat
    f = np.clip(np.minimum(np.minimum(np.arange(2000) - 200, 386 - np.arange(2000))[None], np.minimum(np.arange(1327) - 1076, 1160 - np.arange(1327))[:, None]) / 6, 0, 1)[..., None]
    a[1070:1166, 352:390] = a[1070:1166, 382:420]; a = a * (1 - f) + a[:, np.clip(738 - np.arange(2000), 0, 1999)] * f; r, g, b = a[..., 0], a[..., 1], a[..., 2]
k = Image.new('L', m.size)
if kind == '740': ImageDraw.Draw(k).polygon([(209, 1141), (259, 1084), (376, 1088), (349, 1152)], 255)
mag = np.asarray(k) / 255.; raw = a.copy(); only = kind == '740'; kind = 'gammal' if only else kind
al = 1 - np.clip((g - np.maximum(r, b) - 12) / 150, 0, 1); a[..., 1] = np.minimum(g, np.maximum(r, b) + 1)
l = a.mean(-1, keepdims=True); red = (r - np.maximum(g, b) > 60)[..., None]; a = np.where(red, a, l + (a - l) * .25); a = 255 * (a / 255) ** .74   # hardly any colour, and lighter: the game makes dark parts darker
if kind: a = a * ([.92, .84, .8] if kind == 'epa' else .86)   # as dark as their dashboards; the one of the EPA tractor is brownish
if kind: a = np.where(al[..., None] < .5, 10., a)   # what one sees through the bars of a headrest is dark
out = np.zeros((1250, 1200, 4)); P = 4
def lin(v, y, x):   # bilinear
    y = np.clip(y, 0, v.shape[0] - 1.001); x = np.clip(x, 0, v.shape[1] - 1.001); i = y.astype(int); j = x.astype(int); f = y - i; h = x - j
    if v.ndim == 3: f = f[..., None]; h = h[..., None]
    return (v[i, j] * (1 - h) + v[i, j + 1] * h) * (1 - f) + (v[i + 1, j] * (1 - h) + v[i + 1, j + 1] * h) * f
def put(name, X, Y, c, k):
    h, w = k.shape; q = np.pad(np.dstack([c, k * 255]), ((P, P), (P, P), (0, 0)), mode='edge'); out[Y - P:Y + h + P, X - P:X + w + P] = q; print(name, [X, Y, w, h])
def fill(name, X, Y, w, h, x0, y0, x1, y1, inset=5):   # rows pulled out so that the part reaches both sides
    R = np.linspace(y0, y1 - 1, h); lo = []; hi = []
    for y in R:
        s = np.nonzero(al[int(y), x0:x1] > .9)[0]; lo.append(x0 + s[0]); hi.append(x0 + s[-1])
    sm = lambda v: np.convolve(np.pad(v, 4, mode='edge'), np.ones(9) / 9, 'valid')
    lo = sm(np.array(lo, float)); hi = sm(np.array(hi, float)); t = np.linspace(0, 1, w)[None]; x = (lo[:, None] + inset) * (1 - t) + (hi[:, None] - inset) * t
    put(name, X, Y, lin(a, np.repeat(R[:, None], w, 1), x), np.ones((h, w))); W = hi - lo
    print('   widths', [round(float(W[int(i)] / W.max()), 3) for i in np.linspace(0, h - 1, 11)], 'widest', W.max(), 'mean', out[Y:Y + h, X:X + w, :3].mean((0, 1)).round())
def door(name, X, Y, w, x0, x1, top, belt, bot):   # window top and sill made level: rows 0-30 frame, 30-210 window, 210-520 panel
    x = np.linspace(x0, x1, w)[None]; f = lambda p: np.interp(x[0], [q[0] for q in p], [q[1] for q in p])[None]; t, s, e = f(top), f(belt), f(bot); y = np.arange(520.)[:, None]
    sy = np.where(y < 30, t - (30 - y) * .9, np.where(y < 210, t + (y - 30) / 180 * (s - t), s + (y - 210) / 310 * (e - s))); xx = np.repeat(x, 520, 0); k = lin(al, sy, xx); put(name, X, Y, lin(a, sy, xx), k)
#   the part of the front door behind the picture of the dashboard: up to the handle
edge = [(x, 40 + np.nonzero((al[40:230, x] < .5) & (np.maximum.accumulate(al[40:230, x]) > .9))[0][0]) for x in range(150, 386, 6)]
# where each part lies in the picture. front: belt; back: from, to, top, belt; the others: x0, y0, x1, y1
L = {'': dict(front=[(112, 279), (540, 294)], fot=598, back=(790, 1256, [(790, 132), (1256, 135)], [(790, 289), (1205, 301), (1256, 302)]), seat=(1500, 184, 1830, 480), rest=(1590, 72, 1740, 168), sits=(1490, 484, 1840, 606), benk=(60, 842, 680, 1088), nack=(160, 772, 280, 832), soff=(40, 1094, 700, 1208), golv=(760, 772, 1260, 1212), tak=(1340, 1012, 1930, 1236)),
    'gammal': dict(front=[(112, 264), (384, 273)], fot=606, back=(778, 1266, [(778, 113), (1266, 117)], [(778, 277), (1200, 287), (1266, 288)]), seat=(1500, 180, 1828, 490), rest=(1580, 58, 1760, 150), sits=(1480, 494, 1846, 628), benk=(60, 822, 690, 1080), nack=(154, 732, 292, 808), soff=(36, 1086, 704, 1222), golv=(745, 765, 1270, 1210), tak=(1330, 1012, 1940, 1240)),
    'epa': dict(front=[(112, 287), (384, 293)], fot=606, back=(790, 1256, [(790, 133), (1256, 139)], [(790, 300), (1205, 316), (1256, 317)]), seat=(1510, 194, 1812, 466), rest=(1582, 84, 1740, 166), sits=(1492, 474, 1824, 604), benk=(66, 842, 672, 1086), nack=(160, 764, 276, 826), soff=(48, 1094, 688, 1206), golv=(760, 780, 1255, 1200), tak=(1336, 1012, 1934, 1236))}[kind]
if only:   # rows 0-68 and columns 150-330 of the part `soff` (632 x 120), three times as big
    x0, y0, x1, y1 = L['soff']; rows = [y0 + (y1 - 1 - y0) * i / 119 for i in range(120)]; e = [np.nonzero(al[int(y), x0:x1] > .9)[0][[0, -1]] + x0 for y in rows]
    sm = lambda v: np.convolve(np.pad(np.array(v, float), 4, mode='edge'), np.ones(9) / 9, 'valid')
    v = np.linspace(0, 68, 204); u = np.linspace(150, 330, 540)[None] / 631; lo, hi = (np.interp(v, np.arange(120), sm([p[i] for p in e]))[:, None] for i in (0, 1)); y = np.repeat(np.interp(v, np.arange(120), rows)[:, None], 540, 1); x = (lo + 5) * (1 - u) + (hi - 5) * u
    Image.fromarray(np.dstack([lin(raw * .8, y, x), lin(mag, y, x) * 255]).clip(0, 255).astype('uint8'), 'RGBA').save(sys.argv[2], quality=84, method=6); sys.exit()
door('front', 4, 4, 320, 112, 384, [(112, edge[0][1])] + edge, L['front'], [(0, L['fot']), (600, L['fot'])])
x0, x1, top, belt = L['back']; door('back', 340, 4, 480, x0, x1, top, belt, [(0, L['fot']), (2000, L['fot'])])
hole = [np.nonzero(out[4 + v, 340:820, 3] < 128)[0] for v in (60, 200)]; hole = [h[(h > 20) & (h < 460)] for h in hole]; print('   back window', [(int(h.min()), int(h.max())) for h in hole])
for n, X, Y, w, h, q in [('seat', 836, 4, 300, 300, 5), ('rest', 836, 320, 124, 96, 5), ('sits', 836, 432, 330, 140, 5), ('benk', 4, 540, 600, 250, 5), ('nack', 620, 590, 100, 66, 5), ('soff', 4, 806, 632, 120, 5), ('golv', 740, 590, 440, 420, 12), ('tak', 4, 942, 560, 230, 14)]: fill(n, X, Y, w, h, *L[n], q)
Image.fromarray(out.clip(0, 255).astype('uint8'), 'RGBA').save(sys.argv[2], quality=84, method=6)
