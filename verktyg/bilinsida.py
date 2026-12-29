# The pictures themselves (raw) stay out of the repository.
# python3 bilinsida.py <picture> <out.webp> : a car's inside for forarplats.js. The green windows become clear, the glass of the mirrors dark.
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
m = Image.open(sys.argv[1]).convert('RGB').resize((1536, 1024), Image.LANCZOS); a = np.asarray(m).astype(float)
# the darkest parts are full of coloured squares from the compression, and the game lifts them: there, take the blurred light and hardly any colour
l = a.mean(-1); q = Image.fromarray(l.astype('uint8')).filter(ImageFilter.GaussianBlur(5)); q = np.asarray(q).astype(float); w = np.clip((34 - np.maximum(l, q)) / 16, 0, 1)[..., None]; a = a * (1 - w) + (.35 * l + .65 * q)[..., None] * w; r, g, b = a[..., 0], a[..., 1], a[..., 2]
green = np.clip((g - np.maximum(r, b)) / 170, 0, 1); alpha = 1 - green
# every patch of green on its own: the big ones are windows; one shut in inside a frame is a mirror
im = Image.fromarray(((green > .5) * 255).astype('uint8')).copy(); H, W = green.shape; mirror = np.zeros((H, W), bool); k = 0; near = np.zeros((H, W), bool)
while True:
    q = np.asarray(im); ys, xs = np.nonzero(q == 255)
    if not len(ys): break
    if k > 300: break
    k += 1; ImageDraw.floodfill(im, (int(xs[0]), int(ys[0])), 100); q = np.asarray(im); p = q == 100; n = p.sum(); near |= p & (n > 300); yy, xx = np.nonzero(p); w, h = xx.max() - xx.min() + 1, yy.max() - yy.min() + 1
    edge = xx.min() == 0 or xx.max() == W - 1
    if n < 60000 and (.3 * W < xx.mean() < .7 * W if not edge else 50 < h < 150 and n / (w * h) > .68): mirror |= p; print('mirror', n, w, h)
    else: print('window', n, w, h)
    im = Image.fromarray(np.where(p, 0, q).astype('uint8')).copy()
mm = np.asarray(Image.fromarray((mirror * 255).astype('uint8')).filter(ImageFilter.MaxFilter(7))) > 0
nr = np.asarray(Image.fromarray((near * 255).astype('uint8')).filter(ImageFilter.MaxFilter(17))) > 0; green = np.where(nr, green, 0); alpha = np.where(nr, alpha, 1)   # green lamps and dials stay green
g2 = np.where(nr, np.minimum(g, np.maximum(r, b)), g); o = np.stack([r, g2, b], -1); yy = np.linspace(0, 1, H)[:, None, None]
glass = np.array([112, 124, 134.]) - yy * 60; o = np.where(mm[..., None], o * (1 - green[..., None]) + glass * green[..., None], o); alpha = np.where(mm, 1, alpha)
Image.fromarray(np.dstack([o, alpha * 255]).clip(0, 255).astype('uint8'), 'RGBA').save(sys.argv[2], quality=86, method=6)
