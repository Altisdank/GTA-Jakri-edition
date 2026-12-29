# python3 bilratt.py <picture> <out.webp> [radius] : a steering wheel for forarplats.js, seen from the front on green. The raw picture stays out of the repository.
# The green goes, the wheel is cut to its edges so that every wheel gets the same size, and with a radius (share of the wheel's, .24 or so) the badge in the middle is painted over.
import sys
import numpy as np
from PIL import Image
a = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float); r, g, b = a[..., 0], a[..., 1], a[..., 2]
green = np.clip((g - np.maximum(r, b) - 12) / 110, 0, 1); ys, xs = np.nonzero(green < .5); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
o = np.dstack([r, np.minimum(g, np.maximum(r, b) + 4), b]); k = float(sys.argv[3]) if len(sys.argv) > 3 else 0
if k:
    cx, cy, R = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2; yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]; d = np.hypot(xx - cx, yy - cy) / R; mid = o[(d > k) & (d < k + .015)]
    top, low = (np.median(o[(d > k) & (d < k + .015) & s], 0) for s in ((yy < cy - R * k * .7), (yy > cy + R * k * .7))); t = np.clip((yy - cy) / (R * k) / 2 + .5, 0, 1)[..., None]
    flat = top * (1 - t) + low * t + np.random.default_rng(1).normal(0, 2.2, a.shape[:2])[..., None]; w = np.clip((k - d) / .012, 0, 1)[..., None]; o = o * (1 - w) + flat * w
Image.fromarray(np.dstack([o, (1 - green) * 255]).clip(0, 255).astype('uint8'), 'RGBA').crop((x0, y0, x1, y1)).resize((512, 512), Image.LANCZOS).save(sys.argv[2], quality=88, method=6); print(x0, x1, y0, y1)
