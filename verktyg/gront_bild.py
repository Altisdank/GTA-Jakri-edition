#!/usr/bin/env python3
# Pictures for plants and ground, made from the source sheets. usage: gront_bild.py <folder with NNN.bin> <src/img>
# lov.webp: 3 x 3 squares with branches, tops and flowers that src/gront.js hangs on real trunks. Every branch grows from the left edge to the right.
import sys, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
SRC, OUT = sys.argv[1:3]; T = 512; rnd = np.random.default_rng(5)
src = lambda i: Image.open(f'{SRC}/{i:03d}.bin').convert('RGBA')
def bleed(im):  # colour spreads out under the see-through parts, so no pale rim shows
    a = np.asarray(im).copy(); solid = a[..., 3] > 150; i = nd.distance_transform_edt(~solid, return_distances=False, return_indices=True); a[..., :3] = a[..., :3][i[0], i[1]]; return Image.fromarray(a)
def fit(im, w=T, h=T, m=6, left=True, bottom=False):  # as large as the square allows; the root sits on the edge
    bb = Image.fromarray((np.asarray(im)[..., 3] > 40).astype('uint8') * 255).getbbox(); im = im.crop(bb); k = min((w - m) / im.width, (h - 2 * m) / im.height); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    o = Image.new('RGBA', (w, h)); o.paste(im, (0 if left else (w - im.width) // 2, h - im.height if bottom else (h - im.height) // 2)); return bleed(o)
def ragged(im, root=.16):  # the cut side becomes uneven instead of a straight line
    a = np.asarray(im).copy(); h, w = a.shape[:2]; n = nd.gaussian_filter(rnd.random((h, w)), 7); n = (n - n.min()) / np.ptp(n); x = np.linspace(0, 1, w)[None, :]; c = (a[..., 3] > 100).any(1).nonzero()[0]; y = np.arange(h)[:, None]; e = np.minimum(y - c[0], c[-1] - y) / h  # also along the top and the bottom, where the picture was cut
    q = np.minimum(x / root, e / .085 + .12 + np.clip(x - .55, 0, 1) * 3); a[..., 3] = np.where(q + n * .9 < .75, 0, a[..., 3]); return Image.fromarray(a)
def blossom(im):  # the cream flowers become young leaves
    a = np.asarray(im).astype(float); r, g, b = a[..., 0], a[..., 1], a[..., 2]; k = nd.gaussian_filter(((b > .52 * g) & (r > .86 * g) & (g > 105)).astype(float), 2.2); k = np.clip(k * 1.9, 0, 1)[..., None]; l = a[..., :3].mean(2, keepdims=True); a[..., :3] = a[..., :3] * (1 - k) + l * np.array([.62, .80, .22]) * k; return Image.fromarray(a.clip(0, 255).astype('uint8'))
def grade(im, sat, mul): a = np.asarray(im).astype(float); l = a[..., :3].mean(2, keepdims=True); a[..., :3] = (l + (a[..., :3] - l) * sat) * np.array(mul); return Image.fromarray(a.clip(0, 255).astype('uint8'))

def spruce():  # painted: a flat branch seen from above, twigs in a herring bone, thousands of needles, air between them
    S = 3; W = T * S; im = Image.new('RGBA', (W, W)); d = ImageDraw.Draw(im); mid = W / 2
    def needles(x0, y0, x1, y1, L, dens=3.6, tipc=1):
        n = int(np.hypot(x1 - x0, y1 - y0) / dens); A = np.arctan2(y1 - y0, x1 - x0)
        for t in np.sort(rnd.random(n)):
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t; s = rnd.choice([-1, 1]); a = A + s * (.45 + rnd.random() * .6); l = L * (.65 + rnd.random() * .5) * (1 - .4 * t ** 2); k = .5 + rnd.random() * .8
            c = np.array([58, 88, 52]) * k + np.array([34, 42, 6]) * tipc * max(0, t - .72) * 3; d.line([x, y, x + np.cos(a) * l, y + np.sin(a) * l], fill=(*c.clip(0, 255).astype(int).tolist(), 255), width=4)
    twigs = []
    for i in range(15):
        t = .04 + i / 15 * .88; x = W * t * .95
        for s in (-1, 1):
            L = W * .46 * np.sin(min(1, t * 2.2 + .3) * np.pi / 2) * (1 - t) ** .7 * (.74 + rnd.random() * .4) + W * .03; a = s * (.80 + rnd.random() * .22); twigs.append((x + rnd.random() * 40, mid, x + 20 + np.cos(a) * L, mid + np.sin(a) * L, L))
    for q in twigs:
        x0, y0, x1, y1, L = q; d.line([x0, y0, x1, y1], fill=(84, 64, 42, 255), width=6)
        for f in (.28, .44, .6, .76):
            for s in (-1, 1):
                a = np.arctan2(y1 - y0, x1 - x0) + s * (.6 + rnd.random() * .2); l = L * .36 * (1.1 - f) * (.7 + rnd.random() * .5); x, y = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f; needles(x, y, x + np.cos(a) * l, y + np.sin(a) * l, 27)
        needles(x0, y0, x1, y1, 31, 3)
    d.line([0, mid, W * .95, mid], fill=(88, 66, 44, 255), width=11); needles(0, mid, W * .975, mid, 36, 2.6); return bleed(im.resize((T, T), Image.LANCZOS))

oak, birch, maple, ball, tub, holly, gr = blossom(src(79)), src(73), src(75), src(78), src(70), src(83), src(80)
rot = lambda im, a: im.rotate(a, expand=True, resample=Image.BICUBIC)
tile = [ragged(fit(oak.crop((790, 270, 1254, 760)))), ragged(fit(birch.crop((655, 615, 1245, 935)))), ragged(fit(maple.crop((690, 330, 1254, 720)))),
        ragged(fit(rot(ball.crop((300, 0, 950, 520)), -90))), spruce(), fit(tub.crop((40, 0, 1210, 560)), left=False, bottom=True),
        fit(holly.crop((40, 0, 1231, 1263)), left=False, bottom=True), fit(gr, left=False, bottom=True), ragged(fit(rot(oak.crop((340, 0, 900, 470)), -90)))]
at = Image.new('RGBA', (T * 3, T * 3))
for i, t in enumerate(tile): at.paste(t, (i % 3 * T, i // 3 * T))
at.save(f'{OUT}/lov.webp', quality=72, alpha_quality=60, method=6, exact=True)

def seamless(a, m=70, w=10):  # the light at the two edges is evened out, then a narrow uneven crossing hides the join
    a = a.astype(float)
    for ax in (0, 1):
        a = np.moveaxis(a, ax, 0); n = len(a); e = nd.gaussian_filter1d(a[:4].mean(0) - a[-4:].mean(0), 14, axis=0, mode='wrap') / 2; r = np.clip(1 - np.arange(n) / m, 0, 1)[:, None, None]; a = a - e * r + e * r[::-1]
        k = np.linspace(.5, 0, w)[:, None, None]; p, q = a[:w].copy(), a[-w:][::-1].copy(); a[:w] = p * (1 - k) + q * k; a[-w:] = (q * (1 - k) + p * k)[::-1]; a = np.moveaxis(a, 0, ax)
    return a
def tone(a, mean, con, sat=1): l = a.mean(2, keepdims=True); a = l + (a - l) * sat; a = (a - a.mean((0, 1))) * con + np.array(mean); return Image.fromarray(a.clip(0, 255).astype('uint8'))
def flatten(a, s=90): l = a.mean(2); return a - (nd.gaussian_filter(l, s, mode='wrap') - l.mean())[..., None]   # no large light or dark spots that would show the repeat
rgb = lambda i, w=10: flatten(seamless(np.asarray(src(i).convert('RGB')), w=w))
def put(im, name, s, q): im.resize((s, s), Image.LANCZOS).save(f'{OUT}/{name}.webp', quality=q, method=6)
put(tone(rgb(59), (104, 126, 58), .85, .62), 'grass', 768, 62)
def joint(im):  # the join between two tiles ran straight through a joint: give it back its width, and even out the light from row to row
    q = np.asarray(im.convert('RGB').resize((1024, 1024), Image.LANCZOS)).astype(float); m = q.mean((1, 2)); w = nd.gaussian_filter1d(m, 45, mode='wrap'); q *= (w.mean() / w)[:, None, None]
    m = nd.gaussian_filter1d(nd.gaussian_filter1d(q.mean(2), 3, axis=1).std(1), 1.2); y = 300 + int(np.argmin(m[300:360])); st = q[y - 9:y + 9]; k = (np.arange(4)[:, None, None] + 1) / 5; q = q[5:-5]; st[:4] = q[-4:] * (1 - k) + st[:4] * k; st[-4:] = st[-4:] * (1 - k) + q[:4] * k; return Image.fromarray(np.concatenate([q[4:-4], st]).clip(0, 255).astype('uint8'))
put(joint(tone(rgb(61, 2), (146, 143, 139), .95, .95)), 'cobble', 1024, 58)
put(tone(rgb(63), (88, 89, 92), .5, .35), 'asphalt', 640, 58)
put(tone(rgb(64), (72, 58, 48), .95, .9), 'jord', 512, 66)
put(tone(rgb(65), (84, 112, 40), .9, .85), 'hack', 512, 70)
# bark: brown on the left half, birch on the right half; both go round and up without a join
b = np.asarray(tone(rgb(60), (120, 106, 90), 1, .8).resize((512, 512), Image.LANCZOS)); H = 512; W = 512; n = lambda sx, sy: (lambda q: (q - q.min()) / np.ptp(q))(nd.gaussian_filter(rnd.random((H, W)), (sy, sx), mode='wrap'))
w = np.ones((H, W, 3)) * np.array([222, 219, 210]); w -= (n(40, 5)[..., None] - .5) * 60 + (n(3, 1)[..., None] - .5) * 46; ld = n(16, 1.6); w[ld > .70] = w[ld > .70] * .45 + np.array([40, 34, 30]) * .55; bl = nd.gaussian_filter(n(24, 13), 1); k = np.clip((bl - .74) * 14, 0, 1)[..., None]; w = w * (1 - k) + (np.array([44, 39, 35]) + (n(2, 2)[..., None] - .5) * 60) * k
o = np.concatenate([b, w.clip(0, 255).astype('uint8')], 1); Image.fromarray(o).save(f'{OUT}/bark.webp', quality=64, method=6)
# furniture: bench plank, barrel staves, plain iron
be, tu = src(68).convert('RGB'), src(70).convert('RGB'); m = Image.new('RGB', (512, 256), (60, 62, 66)); m.paste(be.crop((175, 272, 950, 320)).resize((512, 64), Image.LANCZOS), (0, 0)); m.paste(be.crop((175, 374, 950, 420)).resize((512, 64), Image.LANCZOS), (0, 64)); m.paste(tu.crop((330, 640, 930, 1100)).resize((256, 128), Image.LANCZOS), (0, 128))
ir = nd.gaussian_filter(rnd.random((128, 256)), 1.2, mode='wrap'); ir = (ir - ir.mean()) / ir.std(); m.paste(Image.fromarray((np.array([62, 66, 71]) + ir[..., None] * 9).clip(0, 255).astype('uint8')), (256, 128)); m.save(f'{OUT}/ting.webp', quality=80, method=6)
