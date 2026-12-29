# The raw picture stays out of the repository.
# python3 bilkupe.py <picture> <out.webp> : one sheet (doors, seats, floor, roof on green) becomes the parts forarplats.js puts round the driver.
# Every part is pulled out to a full rectangle; how wide it was, row by row, is printed for the table KUPE.
import sys
import numpy as np
from PIL import Image, ImageFilter
m = Image.open(sys.argv[1]).convert('RGB'); assert m.size == (2000, 1327), m.size
a = np.asarray(m).astype(float); r, g, b = a[..., 0], a[..., 1], a[..., 2]
al = 1 - np.clip((g - np.maximum(r, b) - 12) / 150, 0, 1); a[..., 1] = np.minimum(g, np.maximum(r, b) + 1)
l = a.mean(-1, keepdims=True); red = (r - np.maximum(g, b) > 60)[..., None]; a = np.where(red, a, l + (a - l) * .25); a = 255 * (a / 255) ** .74   # hardly any colour, and lighter: the game makes dark parts darker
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
door('front', 4, 4, 320, 112, 384, [(112, edge[0][1])] + edge, [(112, 279), (540, 294)], [(0, 598), (600, 598)])
door('back', 340, 4, 480, 790, 1256, [(790, 132), (1256, 135)], [(790, 289), (1205, 301), (1256, 302)], [(0, 598), (2000, 598)])
fill('seat', 836, 4, 300, 300, 1500, 184, 1830, 480); fill('rest', 836, 320, 124, 96, 1590, 72, 1740, 168); fill('sits', 836, 432, 330, 140, 1490, 484, 1840, 606)
fill('benk', 4, 540, 600, 250, 60, 842, 680, 1088); fill('nack', 620, 590, 100, 66, 160, 772, 280, 832); fill('soff', 4, 806, 632, 120, 40, 1094, 700, 1208)
fill('golv', 740, 590, 440, 420, 760, 772, 1260, 1212, 12); fill('tak', 4, 942, 560, 230, 1340, 1012, 1930, 1236, 14)
Image.fromarray(out.clip(0, 255).astype('uint8'), 'RGBA').save(sys.argv[2], quality=84, method=6)
