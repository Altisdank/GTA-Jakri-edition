# python3 bilratt.py <picture> <out.webp> [x0,y0,x1,y1 ...] : a steering wheel for forarplats.js, seen from the front on green. The raw picture stays out of the repository.
# The green goes and the wheel is cut to its edges, so that every wheel gets the same size. Each box (dots in the raw picture) is a badge to paint over: the leather around it is drawn in over it.
import sys
import numpy as np
from PIL import Image, ImageFilter
a = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float); r, g, b = a[..., 0], a[..., 1], a[..., 2]
green = np.clip((g - np.maximum(r, b) - 12) / 110, 0, 1); ys, xs = np.nonzero(green < .5); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
o = np.dstack([r, np.minimum(g, np.maximum(r, b) + 4), b]); yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]
for q in sys.argv[3:]:
    u0, v0, u1, v1 = map(float, q.split(',')); d = (np.abs((xx - (u0 + u1) / 2) / ((u1 - u0) / 2)) ** 4 + np.abs((yy - (v0 + v1) / 2) / ((v1 - v0) / 2)) ** 4) ** .25
    c = (slice(int(v0) - 14, int(v1) + 15), slice(int(u0) - 14, int(u1) + 15)); f, m = o[c].copy(), d[c] < 1.02; out = np.where(m[..., None], np.median(f[~m], 0), f)
    # the rim of the hole smoothed along, then the inside filled as heat spreads
    s = np.dstack([np.asarray(Image.fromarray(out[..., i].astype('uint8')).filter(ImageFilter.GaussianBlur(4))).astype(float) for i in range(3)]); h = s.copy()
    for _ in range(6000): n = (np.roll(h, 1, 0) + np.roll(h, -1, 0) + np.roll(h, 1, 1) + np.roll(h, -1, 1)) / 4; h = np.where(m[..., None], n, s)
    grain = (f - s)[~m].std() * .6; h += np.random.default_rng(1).normal(0, min(grain, 3), m.shape)[..., None]; w = np.clip((1.02 - d[c]) / .05, 0, 1)[..., None]; o[c] = f * (1 - w) + h * w
Image.fromarray(np.dstack([o, (1 - green) * 255]).clip(0, 255).astype('uint8'), 'RGBA').crop((x0, y0, x1, y1)).resize((512, 512), Image.LANCZOS).save(sys.argv[2], quality=88, method=6)
