# python -I tag_inne_bild.py <folder tag_lund> <out.webp> : the picture sheet of the inside of the purple train, 1024 x 1024 with alpha (0 = hole, half = glass).
# Cut from the owner's pictures T1b (folding seat, ceiling), T2 (window frame), T3b (seat), T4 lila (door, pole, floor), T6 (passage); floor, ceiling, partition and signs are painted in their colours. Prints the cells that src/vagnrum.js holds.
import sys, numpy as np, cv2; from PIL import Image, ImageDraw, ImageFont
D, OUT = sys.argv[1:3]; load = lambda n: np.asarray(Image.open(f'{D}/{n}').convert('RGB')); rng = np.random.default_rng(7)
T1b, T2, T3, T4 = load('T1b_mittgang_fallsaten.png'), load('T2_sidovagg.png'), load('T3b_sate_pilar.png'), load('T4_dorrparti_lila.webp')
S = np.zeros((1024, 1024, 4), np.uint8); S[...] = (120, 115, 118, 255); AT = {}
def put(name, im, x, y, a=255):
    h, w = im.shape[:2]; assert x + w <= 1024 and y + h <= 1024, name; S[y:y+h, x:x+w, :3] = im[..., :3]; S[y:y+h, x:x+w, 3] = im[..., 3] if im.shape[2] == 4 else a
    for n, (X, Y, W, H) in AT.items(): assert x >= X+W or X >= x+w or y >= Y+H or Y >= y+h, (name, n)
    AT[name] = (x, y, w, h)
size = lambda im, w, h: cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)
cut = lambda im, x0, y0, x1, y1, w, h: size(im[y0:y1, x0:x1], w, h)
def flat(im, q, w, h): return cv2.warpPerspective(im, cv2.getPerspectiveTransform(np.float32(q), np.float32([[0, 0], [w, 0], [w, h], [0, h]])), (w, h), flags=cv2.INTER_AREA)
def draw(w, h, f, bg=(0, 0, 0, 0), k=4): i = Image.new('RGBA', (w * k, h * k), bg); f(ImageDraw.Draw(i), k); return np.asarray(i.resize((w, h), Image.LANCZOS))
CREAM = (229, 218, 201); ORANGE = (238, 134, 18); STEEL = (164, 160, 156); GLASS = (176, 196, 196)

# the seat from in front, from the side and from behind: the grey round it is filled with the nearest colour of the seat
def seat(x0, x1, w, h):
    c = T3[2:712, x0:x1].copy(); q = c.astype(int); lum = np.linspace(T3[20, 700].mean(), T3[640, 700].mean(), len(c))[:, None]; m = ((np.abs(q.mean(-1) - lum) < 24) & (np.ptp(q, axis=2) < 9)).astype(np.uint8)
    f = np.zeros((c.shape[0] + 2, c.shape[1] + 2), np.uint8); out = np.zeros_like(m)
    for p in [(0, 0), (c.shape[1] - 1, 0), (0, 300), (c.shape[1] - 1, 300)]:
        if m[p[1], p[0]]: t = m.copy(); cv2.floodFill(t, np.zeros_like(f), p, 2); out |= (t == 2).astype(np.uint8)
    out = cv2.dilate(out, np.ones((5, 5))); _, l = cv2.distanceTransformWithLabels(out, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); idx = np.zeros((l.max() + 1, 3), np.uint8); idx[l[out == 0]] = c[out == 0]; return size(idx[l], w, h)
put('front', seat(195, 588, 256, 448), 0, 0); put('side', seat(820, 1336, 288, 400), 256, 0); put('back', seat(1600, 1980, 224, 448), 544, 0)
put('pole', cut(T4, 245, 300, 276, 600, 32, 128), 992, 0)
put('fold', flat(T1b, [(233, 541), (349, 526), (351, 742), (233, 801)], 128, 288), 768, 0)

# door: the picture's leaf, with the window stretched to the place it has from outside (alpha 0) ; the right one has the button
def leaf(x0, x1, wx0, wx1, w, h):
    src = T4[177:834, x0:x1]; H, W = src.shape[:2]; ys = [0, (212 - 177), (606 - 177), (766 - 177), H]; yd = [0, .075, .605, .87, 1]; xs = [0, wx0 - x0, wx1 - x0, W]; xd = [0, .175, .825, 1]
    yy = np.interp((np.arange(h) + .5) / h, yd, ys); xx = np.interp((np.arange(w) + .5) / w, xd, xs); im = cv2.remap(src, np.float32(np.tile(xx, (h, 1))), np.float32(np.tile(yy[:, None], (1, w))), cv2.INTER_AREA)
    a = draw(w, h, lambda d, k: d.rounded_rectangle([w * k * .175 + 7 * k, h * k * .075 + 7 * k, w * k * .825 - 7 * k, h * k * .605 - 7 * k], 24 * k, fill=(0, 0, 0, 255)))[..., 3]; r = im.copy(); r[a > 0] = (18, 18, 20); return np.dstack([r, 255 - a])
put('doorL', leaf(397, 757, 470, 688, 160, 400), 0, 448); put('doorR', leaf(780, 1142, 849, 1067, 160, 400), 160, 448)
# the button would be stretched by the lengthening of the door: put back round
b = size(T4[468:520, 784:836], 24, 24); m = draw(24, 24, lambda d, k: d.ellipse([k, k, 23 * k, 23 * k], fill=(255, 255, 255, 255)))[..., 3:] / 255.; q = S[448:848, 160:320]; base = q[208:210, 5:24, :3].mean((0, 1)); q[160:206, 3:25, :3] = base; q[172:196, 2:26, :3] = (b * m + q[172:196, 2:26, :3] * (1 - m)).astype(np.uint8)

# window: corners of the picture's frame kept, the middle of each side stretched; outside it wall colour, inside it a hole
def win(w, h):
    src = T2[150:546, 303:1232]; H, W = src.shape[:2]; c = 74; k = .52; n = int(c * k); xs = np.interp(np.arange(w) + .5, [0, n, w - n, w], [0, c, W - c, W]); ys = np.interp(np.arange(h) + .5, [0, n, h - n, h], [0, c, H - c, H])
    im = cv2.remap(src, np.float32(np.tile(xs, (h, 1))), np.float32(np.tile(ys[:, None], (1, w))), cv2.INTER_AREA); e = 19; a = draw(w, h, lambda d, k: d.rounded_rectangle([e * k, e * k, (w - e) * k, (h - e) * k], 17 * k, fill=(0, 0, 0, 255)))[..., 3]; im = im.copy(); im[a > 0] = (20, 20, 22); return np.dstack([im, 255 - a])
put('win', win(256, 256), 320, 448)
grain = lambda w, h, s, c: np.clip(np.array(c) + cv2.GaussianBlur(rng.normal(0, 1, (h * 1, w * 1)).astype(np.float32), (0, 0), .6)[..., None] * s, 0, 255).astype(np.uint8)
put('plain', np.full((32, 32, 3), 255, np.uint8), 992, 128)

# floor: grey with specks, seamless
f = np.full((256, 256, 3), (104, 104, 109), np.float32); wrapn = lambda s: (lambda n: cv2.GaussianBlur(np.tile(n, (3, 3)), (0, 0), s)[256:512, 256:512])(rng.normal(0, 1, (256, 256)).astype(np.float32)); f += (wrapn(.7) * 9 + wrapn(12) * 90)[..., None]
for _ in range(2600): x, y = rng.integers(0, 256, 2); f[y, x] += rng.choice([-26, 24, 40])
put('floor', np.clip(f, 0, 255).astype(np.uint8), 576, 448)
# ceiling across the carriage (picture: across = u): panels with seams, perforated middle, two lamps in rails
def ceil(d, k):
    W, H = 256 * k, 256 * k; seam = (184, 176, 168)
    for x in (.02, .235, .37, .63, .765, .98): d.line([x * W, 0, x * W, H], fill=seam, width=int(1.4 * k))
    d.line([0, 1, W, 1], fill=seam, width=int(1.4 * k)); d.line([.37 * W, H / 2, .63 * W, H / 2], fill=seam, width=k)
    for y0 in (.05, .55):
        for i in range(17):
            for j in range(25): x, y = (.405 + i * .19 / 16) * W, (y0 + .02 + j * .37 / 24) * H; d.ellipse([x - .95 * k, y - .95 * k, x + .95 * k, y + .95 * k], fill=(150, 142, 136))
put('ceil', size(draw(256, 256, ceil, (*[min(255, c + 8) for c in CREAM], 255))[..., :3], 192, 256), 832, 448)
put('lamp', draw(32, 128, lambda d, k: d.rounded_rectangle([2 * k, 2 * k, 30 * k, 126 * k], 7 * k, fill=(255, 250, 240, 255)), (150, 146, 142, 255))[..., :3], 992, 160)
# wall: one tile of cream panels with a seam, and the strip along the floor with the heater's grille
put('wall', draw(96, 160, lambda d, k: (d.line([94 * k, 0, 94 * k, 160 * k], fill=(190, 178, 160, 255), width=int(1.5 * k)), d.line([95.5 * k, 0, 95.5 * k, 160 * k], fill=(243, 235, 222, 255), width=k)), (*CREAM, 255))[..., :3], 896, 0)
def vent(d, k):
    d.rectangle([0, 0, 256 * k, 6 * k], fill=(176, 172, 168)); d.rectangle([0, 40 * k, 256 * k, 48 * k], fill=(70, 70, 73))
    for x0 in (10, 92, 174):
        for i in range(24):
            for j in range(8): d.rectangle([(x0 + i * 3) * k, (12 + j * 3.2) * k, (x0 + i * 3 + 1.7) * k, (12 + j * 3.2 + 1.8) * k], fill=(52, 52, 56))
put('vent', draw(256, 48, vent, (112, 111, 114, 255))[..., :3], 320, 704)
# partition from the wall (left) to the pole (right): the orange panel with its waist, a dark edge, glass with frosted bands
W, H = 192, 448
def edge(t): return .33 - .19 * np.exp(-((t - .6) / .2) ** 2)
def part(d, k):
    d.rectangle([0, 0, W * k, H * k], fill=(*GLASS, 66))
    for y0, y1 in ((.30, .385), (.41, .495), (.52, .605)): d.rectangle([0, y0 * H * k, W * k, y1 * H * k], fill=(206, 218, 218, 178))
    p = [(edge(i / 60) * W * k, i / 60 * H * k) for i in range(61)]; d.polygon([(0, 0), *p, (0, H * k)], fill=(*ORANGE, 255)); d.line(p, fill=(58, 44, 34, 255), width=int(2.2 * k)); d.rectangle([0, .93 * H * k, W * k, H * k], fill=(*STEEL, 255)); d.rectangle([0, 0, W * k, .014 * H * k], fill=(*STEEL, 255))
put('frost', draw(96, 160, lambda d, k: (d.rounded_rectangle([0, 0, 96 * k, 160 * k], 16 * k, fill=(*GLASS, 60)), [d.rectangle([0, y * k, 96 * k, (y + 27) * k], fill=(212, 224, 224, 178)) for y in (22, 60, 98)]), (0, 0, 0, 0)), 512, 752)
put('part', size(draw(W, H, part), W, 272), 320, 752)
# the way to the next carriage: dark folds, and the door to the driver's cab
def cab(d, k): d.rectangle([4 * k, 3 * k, 92 * k, 200 * k], fill=(96, 110, 126)); d.rounded_rectangle([24 * k, 22 * k, 72 * k, 104 * k], 9 * k, fill=(16, 18, 24)); d.rounded_rectangle([28 * k, 26 * k, 68 * k, 100 * k], 6 * k, fill=(30, 36, 46)); d.rounded_rectangle([78 * k, 106 * k, 84 * k, 126 * k], 3 * k, fill=(196, 194, 190)); d.rectangle([4 * k, 180 * k, 92 * k, 200 * k], fill=STEEL)
put('cab', draw(96, 200, cab, (*STEEL, 255))[..., :3], 608, 752)
# a screen with a line of dots, no words
def screen(d, k):
    d.rounded_rectangle([0, 0, 192 * k, 56 * k], 5 * k, fill=(20, 20, 24)); d.rectangle([5 * k, 5 * k, 187 * k, 51 * k], fill=(58, 30, 98)); d.rectangle([5 * k, 5 * k, 187 * k, 17 * k], fill=(240, 236, 246)); d.line([20 * k, 34 * k, 172 * k, 34 * k], fill=(255, 255, 255), width=3 * k)
    for i in range(6): x = 20 + i * 30.4; r = 6 if i == 3 else 4; d.ellipse([(x - r) * k, (34 - r) * k, (x + r) * k, (34 + r) * k], fill=(255, 196, 44) if i == 3 else (255, 255, 255))
    d.polygon([(12 * k, 7 * k), (22 * k, 11 * k), (12 * k, 15 * k)], fill=(92, 50, 150))
put('screen', draw(192, 56, screen, (20, 20, 24, 255))[..., :3], 704, 752)
put('cloth', size(load('T5_tyg_pilar.png')[:1024, :1024], 128, 128), 704, 816)
# the passage (T6): brushed floor plate with its riveted edge below, and the cream panel with a perforated square low down
T6 = load('T6_vagnpassage.png'); put('plate', flat(T6, [(505, 779), (1031, 779), (1095, 866), (441, 866)], 192, 96), 128, 852)
def panel(d, k):
    line = (168, 156, 140); d.rounded_rectangle([10 * k, 6 * k, 118 * k, 126 * k], 7 * k, outline=line, width=k); d.rounded_rectangle([10 * k, 130 * k, 118 * k, 163 * k], 4 * k, outline=line, width=k); d.ellipse([17 * k, 24 * k, 22 * k, 26 * k], fill=(120, 116, 112)); d.rectangle([0, 165 * k, 128 * k, 176 * k], fill=(158, 155, 152))
    for i in range(30):
        for j in range(9): d.rectangle([(19 + i * 3) * k, (134 + j * 2.8) * k, (20.7 + i * 3) * k, (135.5 + j * 2.8) * k], fill=(104, 98, 92))
put('panel', draw(128, 172, panel, (*CREAM, 255), 6)[..., :3], 0, 850)
im = Image.fromarray(S); im.save(OUT, 'webp', quality=88, method=6, exact=True); print('const AT =', {k: list(v) for k, v in AT.items()})
