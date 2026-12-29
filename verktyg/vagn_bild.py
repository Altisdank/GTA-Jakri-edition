# Pictures for the tank and the ride-on mower, cut from their sheets: python3 -I verktyg/vagn_bild.py <folder with 035.bin and 025.bin> src/img/hd_vagn.webp
# One 1024 picture with tiles (paint, steel, tread, plastic, foot mat) and cut-outs (rim, lamps). src/hd_vagn.js knows where each one lies.
import sys, numpy as np, cv2
from PIL import Image
src, out = sys.argv[1:3]; rng = np.random.default_rng(5)
def sheet(n):
    a = np.asarray(Image.open(f'{src}/{n}.bin').convert('RGBA')).astype(np.float32); return a[..., :3]
T, M = sheet('035'), sheet('025'); A = np.zeros((1024, 1024, 3), np.float32)
def put(x, y, im): A[y:y + im.shape[0], x:x + im.shape[1]] = im
def up(a, k): return cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)
def quilt(srcs, n, p, o):
    """a tile that repeats: patches laid with overlap, the one that fits best is taken, soft seams"""
    s = p - o; m = n // s; N = m * s; R = np.zeros((N, N, 3), np.float32); W = np.zeros((N, N, 1), np.float32)
    r = np.minimum(np.arange(p) + 1, np.arange(p, 0, -1)).clip(0, o) / o; w = (np.outer(r, r)[..., None]).astype(np.float32)
    for j in range(m):
        for i in range(m):
            yy = (np.arange(p) + j * s) % N; xx = (np.arange(p) + i * s) % N; have = R[np.ix_(yy, xx)] / np.maximum(W[np.ix_(yy, xx)], 1e-3); hw = np.minimum(W[np.ix_(yy, xx)], 1); best = None
            for _ in range(60):
                a = srcs[rng.integers(len(srcs))]; y = rng.integers(a.shape[0] - p + 1); x = rng.integers(a.shape[1] - p + 1); c = a[y:y + p, x:x + p]
                if rng.random() < .5: c = c[:, ::-1]
                e = ((c - have) ** 2 * hw).sum()
                if best is None or e < best[0]: best = (e, c)
            R[np.ix_(yy, xx)] += best[1] * w; W[np.ix_(yy, xx)] += w
    return cv2.resize(R / W, (n, n), interpolation=cv2.INTER_CUBIC)
def noise(n, f, sx=1, sy=1):
    q = np.fft.fft2(rng.standard_normal((n, n))); a = np.fft.fftfreq(n) * n; r = np.hypot(a[None] * sx, a[:, None] * sy); q *= np.exp(-(r / f) ** 2); z = np.fft.ifft2(q).real; return ((z - z.mean()) / z.std()).astype(np.float32)[..., None]
def even(a, k):
    """takes away slow light and shade so that the tile does not show its repeats"""
    n = a.shape[0]; b = cv2.GaussianBlur(np.tile(a, (3, 3, 1)), (0, 0), k)[n:2 * n, n:2 * n]; return a * (.35 + .65 * a.mean((0, 1)) / np.maximum(b, 1))
def flakes(n, count, rad):
    m = np.zeros((n, n), np.float32)
    for _ in range(count):
        x, y = rng.integers(n, size=2); r = rad * rng.random() ** 2 + .7; pts = np.array([[x + np.cos(t) * r * rng.uniform(.5, 1.3), y + np.sin(t) * r * rng.uniform(.5, 1.3)] for t in np.linspace(0, 6.28, 9)[:-1]])
        for dx in (-n, 0, n):
            for dy in (-n, 0, n): cv2.fillPoly(m, [np.int32((pts + [dx, dy]) * 16)], 1., cv2.LINE_AA, 4)
    return m[..., None]
def scratches(n, count, L):
    m = np.zeros((n, n), np.float32)
    for _ in range(count):
        x, y = rng.integers(n, size=2); t = rng.normal(1.57, .5); l = L * rng.random() ** 2 + 5; d = np.array([np.cos(t), np.sin(t)]) * l
        for dx in (-n, 0, n):
            for dy in (-n, 0, n): cv2.line(m, tuple(int(v * 16) for v in (x + dx, y + dy)), tuple(int(v * 16) for v in (x + dx + d[0], y + dy + d[1])), float(rng.uniform(.3, 1)), 1, cv2.LINE_AA, 4)
    return m[..., None]
# red paint: plain pieces of the plates, joined to a tile
p = [T[y0:y1, x0:x1] for x0, y0, x1, y1 in [(1274, 184, 1314, 211), (1216, 186, 1268, 211), (1324, 184, 1350, 211), (1394, 184, 1438, 211), (1244, 124, 1300, 142), (1236, 824, 1288, 838), (1235, 846, 1285, 864), (1170, 772, 1220, 792), (1170, 898, 1220, 912), (1160, 800, 1202, 830)]]
p = [up(q, 4) for q in p]; red = even(quilt(p, 512, 52, 20), 60); mean = np.array([164, 36, 37], np.float32); red *= mean / red.mean((0, 1)); base = red.copy()
red = mean + (red - mean) * 1.15; red *= 1 + .045 * noise(512, 90) + .035 * noise(512, 26, .6, 2.5) + .03 * noise(512, 200)
d = noise(512, 9) + .7 * noise(512, 22, 2.4, .5) + .35 * noise(512, 70); d = (d / d.std() - .25).clip(0, 1.6) / 1.6; red *= 1 - np.array([.2, .27, .26], np.float32) * d; s = scratches(512, 150, 60); red = red * (1 - .2 * s) + np.array([215, 90, 88]) * .2 * s; f = flakes(512, 90, 3); red = red * (1 - .75 * f) + np.array([62, 26, 27]) * .75 * f; f = np.roll(f, (-1, -1), (0, 1)) * (1 - f); red += f * 28
put(0, 0, red)
# worn steel and rubber of the tracks, grey so that the colour comes from the mesh
g = up(T[222:236, 93:117], 11)[:150, :256].mean(2, keepdims=True); g = cv2.resize(g, (256, 256), interpolation=cv2.INTER_CUBIC)[..., None]; g = (g + g[::-1] + g[:, ::-1] + g[::-1, ::-1]) / 4; g = even(np.repeat(g, 3, 2), 30); g *= 128 / g.mean(); g = 128 + (g - 128) * .6; g *= 1 + .1 * noise(256, 60) + .06 * noise(256, 20); s = scratches(256, 60, 30); g = g * (1 - .3 * s) + 190 * .3 * s; put(512, 0, g)
# tread of the mower tyres, seen from behind (left tyre): the middle rows, made to repeat round the wheel
t = M[540:618, 638:694]; t = cv2.resize(t, (256, 332), interpolation=cv2.INTER_CUBIC); k = 76; w = np.linspace(0, 1, k)[:, None, None]; t2 = t[:256].copy(); t2[:k] = t[:k] * w + t[256:256 + k] * (1 - w); t2 = t2.mean(2, keepdims=True); col = cv2.GaussianBlur(t2, (0, 0), 40)[..., None]; t2 = t2 / col * 105; t2 = np.repeat(105 + (t2 - 105) * 1.35, 3, 2) * (1 + .05 * noise(256, 80)); put(768, 0, t2)
# rim of the rear wheel straight from the side
cx, cy, r = 1056 + 1141 / 3, 10 + 694 / 3, 37.5; put(512, 256, cv2.warpAffine(M, np.float32([[2 * r / 256, 0, cx - r], [0, 2 * r / 256, cy - r]]), (256, 256), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP))
# lamps, straightened
def flat(im, q, w, h): return cv2.warpPerspective(im, cv2.getPerspectiveTransform(np.float32(q), np.float32([[0, 0], [w, 0], [w, h], [0, h]])), (w, h), flags=cv2.INTER_CUBIC)
e = lambda *p: [(550 + x / 3, y / 3) for x, y in p]; put(768, 256, flat(M, e((403, 490), (541, 462), (527, 538), (400, 553)), 256, 128))
c = lambda *p: [(70 + x / 3, 10 + y / 3) for x, y in p]; put(768, 384, flat(T, c((293, 522), (374, 522), (374, 563), (293, 563)), 128, 64))
d = lambda *p: [(600 + x / 3, 340 + y / 3) for x, y in p]; put(896, 384, flat(T, d((76, 524), (214, 524), (214, 572), (76, 572)), 128, 64))
# black plastic with a fine grain, and the ribbed mat under the feet
q = 118 + 9 * noise(256, 90) + 5 * noise(256, 30); s = scratches(256, 40, 26); put(0, 512, np.repeat(q * (1 - .15 * s) + 170 * .15 * s, 3, 2))
b = lambda *p: [(1040 + x / 3, 710 + y / 3) for x, y in p]; m = flat(M, b((610, 140), (840, 140), (840, 235), (590, 235)), 256, 128).mean(2, keepdims=True); m = m / cv2.GaussianBlur(m, (0, 0), 30)[..., None] * 110; put(256, 512, np.repeat(110 + (m - 110) * 1.4, 3, 2))
Image.fromarray(A[:768].clip(0, 255).astype(np.uint8)).save(out, quality=84, method=6); import os; print(os.path.getsize(out))
