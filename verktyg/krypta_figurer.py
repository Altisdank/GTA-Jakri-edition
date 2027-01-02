# Finn and the nun from the owner's reference sheets -> src/finn.bin, src/nunna.bin (shape) and src/img/finn.webp, nunna.webp, sten.webp (pictures).
# Usage: python verktyg/krypta_figurer.py <folder with Ref-04, Ref-10 and Ref-12> [finn|nunna]      Needs only numpy, scipy, opencv, pillow.
# All measures are pixels in the sheets: x and y in the front view, z in the left profile (small = forward). The picture is not unwrapped: the game projects front, side and back views onto the body (src/krypta_figur.js).
import sys, glob, json, struct, os
import numpy as np, cv2
from scipy import ndimage as N
SRC = sys.argv[1]; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src')
read = lambda n: cv2.imread(glob.glob(f'{SRC}/{n}*.png')[0]).astype(np.float32)
ip = lambda y, t, k=1: float(np.interp(y, [a[0] for a in t], [a[k] for a in t]))

class Vol:
    def __init__(s, x, y, z, v):
        s.v = v; s.xs, s.ys, s.zs = (np.arange(a, b + v, v, dtype=np.float32) for a, b in (x, y, z)); s.X, s.Z = np.meshgrid(s.xs, s.zs, indexing='ij')
        s.F = np.full((len(s.ys), len(s.xs), len(s.zs)), -30., np.float32); s.L = np.zeros(s.F.shape, np.uint8)
    def put(s, i, G, lab, k=0):      # k = how softly it grows together with what is there
        m = G > s.F[i]; s.L[i][m] = lab; A = s.F[i]
        s.F[i] = np.where(m, G, A) + (np.maximum(k - np.abs(G - A), 0) ** 2 / (4 * k) if k else 0)
    def sl(s, i, x0, x1, z0, z1, lab, n=2.2, k=0):
        a, b = max(1., (x1 - x0) / 2), max(1., (z1 - z0) / 2); q = (np.abs((s.X - (x0 + x1) / 2) / a) ** n + np.abs((s.Z - (z0 + z1) / 2) / b) ** n) ** (1 / n); s.put(i, np.clip((1 - q) * min(a, b), -30, 60), lab, k)
    def tab(s, t, lab, n=2.2, k=0, mir=0):   # table of (y, x0, x1, z0, z1); mir = mirrored about this x as well
        for i, y in enumerate(s.ys):
            if t[0][0] <= y <= t[-1][0]:
                r = [ip(y, t, j) for j in (1, 2, 3, 4)]; s.sl(i, *r, lab, n, k)
                if mir: s.sl(i, 2 * mir - r[1], 2 * mir - r[0], *r[2:], lab + 1, n, k)
    def ball(s, x, y, z, rx, ry, rz, lab, k=0):
        for i, Y in enumerate(s.ys):
            if abs(Y - y) < ry * 2: s.put(i, np.clip((1 - np.sqrt(((s.X - x) / rx) ** 2 + ((Y - y) / ry) ** 2 + ((s.Z - z) / rz) ** 2)) * min(rx, ry, rz), -30, 60), lab, k)
    def mesh(s, blur=.8):            # surface nets: one point per cell the surface passes through
        F = np.pad(N.gaussian_filter(s.F, blur), 1, constant_values=-30); L = np.pad(s.L, 1); S = F > 0
        cells = np.zeros(tuple(a - 1 for a in F.shape), np.int8); C = [(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)]; cut = lambda A, c: A[tuple(slice(o, A.shape[i] - 1 + o) for i, o in enumerate(c))]
        for c in C: cells += cut(S, c)
        act = (cells > 0) & (cells < 8); at = np.argwhere(act); idx = -np.ones(act.shape, np.int32); idx[act] = np.arange(len(at)); P = np.zeros((len(at), 3)); w = np.zeros(len(at))
        for a in C:
            for ax in range(3):
                if a[ax]: continue
                b = list(a); b[ax] = 1; fa, fb = (cut(F, tuple(c))[act] for c in (a, b)); m = (fa > 0) != (fb > 0); t = np.where(m, fa / np.where(m, fa - fb, 1), 0); p = np.tile(np.array(a, float), (len(at), 1)); p[:, ax] = t; P[m] += p[m]; w[m] += 1
        P = at + P / w[:, None]; lab = np.zeros(len(at), np.uint8); best = np.full(len(at), -99.)
        for c in C: f = cut(F, c)[act]; m = f > best; best[m] = f[m]; lab[m] = cut(L, c)[act][m]
        T = []
        for ax in range(3):
            u, v = [k for k in range(3) if k != ax]; lo = [slice(1, n - 1) for n in F.shape]; lo[ax] = slice(0, F.shape[ax] - 1); hi = list(lo); hi[ax] = slice(1, F.shape[ax]); A, B = S[tuple(lo)], S[tuple(hi)]
            for d in (0, 1):
                e = np.argwhere((A & ~B) if d else (~A & B)); e[:, u] += 1; e[:, v] += 1
                q = [];
                for du, dv in ((0, 0), (1, 0), (1, 1), (0, 1)): g = e.copy(); g[:, u] -= du; g[:, v] -= dv; q.append(idx[g[:, 0], g[:, 1], g[:, 2]])
                q = np.stack(q, 1); q = q[:, ::-1] if d ^ (ax == 1) else q; T += [q[:, [0, 1, 2]], q[:, [0, 2, 3]]]
        P = (P - 1) * s.v; return np.c_[P[:, 1] + s.xs[0], P[:, 0] + s.ys[0], P[:, 2] + s.zs[0]], np.concatenate(T), lab

def normals(P, f): n = np.zeros_like(P); c = np.cross(P[f[:, 1]] - P[f[:, 0]], P[f[:, 2]] - P[f[:, 0]]); [np.add.at(n, f[:, k], c) for k in range(3)]; return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
def smooth(P, f, n, lam=.5):
    import scipy.sparse as sp
    e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); A = sp.coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(len(P),) * 2).tocsr(); d = np.asarray(A.sum(1)).ravel()[:, None]
    for _ in range(n):
        for k in (lam, -lam * 1.04): P = P + k * ((A @ P) / d - P)
    return P
def spread(im, mask, er=2):          # the picture's colours go on past the outline, so that no background gets onto the body
    m = N.binary_erosion(mask, iterations=er); i = N.distance_transform_edt(~m, return_distances=False, return_indices=True); return im[i[0], i[1]]
def biggest(m): l, n = N.label(N.binary_opening(m, iterations=1)); return N.binary_fill_holes(l == 1 + np.argmax(N.sum(m, l, range(1, n + 1))))
def outline(m):                      # dark cracks and shadows inside belong to him too; only specks outside are dropped
    m = N.binary_closing(np.pad(m, 8), iterations=4)[8:-8, 8:-8]; l, n = N.label(m); k = N.sum(m, l, range(1, n + 1)); m = np.isin(l, 1 + np.where(k > 250)[0]); h, n = N.label(~m); k = N.sum(~m, h, range(1, n + 1)); return m | np.isin(h, 1 + np.where(k < 220)[0])
def crop(a, x0, y0, x1, y1): return a[y0:y1, x0:x1].copy()
def relief(P, n, im, x0, y0, K, amp, use, sig):    # dark cracks go in, bright ridges come out
    g = im.mean(2); h = g - cv2.GaussianBlur(g, (0, 0), sig); h = np.clip(h / 30, -1, 1); v = N.map_coordinates(h, [(P[:, 1] - y0) * K, (use - x0) * K], order=1, mode='nearest'); return v * amp
def sheet(name, cells, H, q=88):     # cells side by side, each (picture, x0, y0, pixels per unit); gives back where each one lies, as u = a * x + b, v = c * y + d
    W = sum(round(c[0].shape[1] * H / c[0].shape[0]) + 8 for c in cells); im = np.zeros((H, W, 3), np.float32); x = 0; o = []
    for (c, x0, y0, K) in cells:
        w = round(c.shape[1] * H / c.shape[0]); im[:, x:x + w] = cv2.resize(c, (w, H), interpolation=cv2.INTER_CUBIC if H > c.shape[0] else cv2.INTER_AREA); im[:, x + w:x + w + 8] = im[:, x + w - 1:x + w]; sx, sy = K * w / c.shape[1], K * H / c.shape[0]; o.append([sx / W, (x - x0 * sx) / W, sy / H, -y0 * sy / H]); x += w + 8
    bl = cv2.GaussianBlur(im, (0, 0), 2); im = np.clip(im + (im - bl) * .5, 0, 255).astype(np.uint8); cv2.imwrite(f'{OUT}/img/{name}.webp', im, [cv2.IMWRITE_WEBP_QUALITY, q]); print(name, im.shape, os.path.getsize(f'{OUT}/img/{name}.webp') // 1024, 'KB'); return o
def write(name, meta, meshes, s, cx, cz, yb):      # metres: x to the figure's left, y up, z forward
    b = b''
    for m in meshes:
        P, f, n = m['P'], m['f'], m['n']; M = np.c_[(P[:, 0] - cx) * s, (yb - P[:, 1]) * s, (cz - P[:, 2]) * s]; n = np.c_[n[:, 0], -n[:, 1], -n[:, 2]]; assert len(M) < 65536; t = np.cross(M[f[:, 1]] - M[f[:, 0]], M[f[:, 2]] - M[f[:, 0]]); f = f if (t * n[f[:, 0]]).sum() > 0 else f[:, ::-1]
        e = lambda a, T: (lambda r: r + b'\0' * (-len(r) % 4))(np.ascontiguousarray(a).astype(T).tobytes())
        b += struct.pack('<II', len(M), f.size) + e(np.round(M * 8000), np.int16) + e(np.round(n * 127), np.int8) + e(f, np.uint16) + e(m.get('B', np.zeros((len(M), 2))), np.uint8) + e(np.round(m.get('w', np.zeros(len(M))) * 255), np.uint8) + e(m.get('side', np.zeros(len(M))), np.uint8); print(' ', m['name'], len(M), 'points', len(f), 'triangles')
    h = json.dumps(meta).encode(); h += b' ' * (-len(h) % 4); open(f'{OUT}/{name}.bin', 'wb').write(struct.pack('<II', len(h), len(meshes)) + h + b); print(name + '.bin', (len(b) + len(h)) // 1024, 'KB')
st = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))

def finn():
    A = read('Ref-10'); s = 2.72 / 437; cx, cz, yb = 123.5, 552, 513
    lum = lambda c: c.max(2) > 44
    fr, sd, bk = crop(A, 4, 66, 246, 522), crop(A, 474, 66, 620, 522), crop(A, 846, 66, 1092, 522); M = [outline(lum(c)) for c in (fr, sd, bk)]; fr, sd, bk = (spread(c, m) for c, m in zip((fr, sd, bk), M))
    def runs(y): r = np.where(np.diff(np.r_[0, M[0][int(np.clip(y - 66, 0, 455))].astype(int), 0]))[0]; return [(a + 4, b + 4) for a, b in zip(r[::2], r[1::2]) if b - a > 3]
    V = Vol((2, 246), (112, 516), (474, 616), 3.6); T, AL, LEG, CL = 1, 2, 4, 6      # arms 2 = right (left in the picture), 3 = left; legs 4, 5
    V.tab([(112, 100, 147, 530, 580), (122, 88, 159, 532, 592), (132, 78, 169, 524, 602), (142, 72, 175, 515, 607), (160, 69, 178, 505, 611), (180, 69, 178, 499, 611), (196, 71, 176, 500, 607), (206, 74, 173, 504, 604), (225, 77, 170, 499, 600), (240, 78, 169, 497, 598), (262, 76, 171, 497, 600), (285, 72, 175, 508, 598)], T, 2.5)
    for g in (-1, 1): V.ball(cx + g * 27, 181, 516, 27, 21, 20, T, 3)
    V.tab([(239, 76, 171, 494, 602), (243, 73, 174, 491, 604), (258, 73, 174, 490, 604), (262, 76, 171, 493, 602)], CL, 2.6)
    V.tab([(256, 80, 167, 494, 520), (275, 90, 157, 494, 516), (300, 99, 149, 496, 511), (330, 103.5, 148, 498, 510), (404, 104, 148.5, 499, 510)], CL, 4)
    V.tab([(256, 74, 173, 560, 604), (300, 68, 179, 572, 605), (340, 66, 181, 584, 604), (396, 68, 179, 592, 606)], CL, 3)
    for i, y in enumerate(V.ys):
        R = runs(y)
        if 138 <= y < 282:
            o = (R[0][0], R[-1][1]); inn = ip(y, [(138, 74), (150, 78), (180, 74), (200, 70), (220, 65), (240, 61), (262, 57), (282, 47)]); z = [ip(y, [(138, 545, 578), (146, 535, 588), (160, 530, 593), (180, 533, 592), (200, 538, 590), (225, 532, 589), (240, 523, 581), (260, 512, 567), (282, 504, 551)], k) for k in (1, 2)]
            V.sl(i, o[0], inn, *z, AL, 2.2, 4); V.sl(i, 2 * cx - inn, o[1], *z, AL + 1, 2.2, 4)
        if 276 <= y < 356:
            hands = [(a, min(b, 62)) for a, b in R if a < 48], [(max(a, 185), b) for a, b in R if b > 199][::-1]      # the two sides, each from the outside in
            for lab, H in ((AL, hands[0] or [(2 * cx - b, 2 * cx - a) for a, b in hands[1]]), (AL + 1, hands[1] or [(2 * cx - b, 2 * cx - a) for a, b in hands[0]])):
                if H: V.sl(i, *H[0], ip(y, [(276, 505), (300, 497), (330, 493), (356, 508)]), ip(y, [(276, 552), (300, 547), (330, 540), (356, 530)]), lab, 2.6, 2)
                if len(H) > 1: V.sl(i, *H[1], 496, 514, lab, 2, 2)
        if 262 <= y < 515:
            L = (ip(y, [(262, 73), (280, 68), (300, 64), (330, 63), (360, 63), (380, 60), (400, 53), (420, 50), (440, 51), (458, 49), (470, 47), (480, 42), (492, 33), (512, 31)]), ip(y, [(262, 118), (300, 110), (330, 105), (360, 102), (380, 101), (400, 103), (420, 106), (440, 103), (460, 98), (480, 98), (512, 99)]))
            z = [ip(y, [(262, 512, 592), (300, 512, 588), (340, 512, 580), (365, 514, 577), (385, 519, 584), (405, 526, 591), (440, 531, 592), (462, 531, 592), (472, 528, 594), (482, 510, 597), (492, 496, 598), (503, 482, 598), (513, 479, 598)], k) for k in (1, 2)]; n = 2.3 if y < 480 else 3.2
            V.sl(i, *L, *z, LEG, n, 2); V.sl(i, 2 * cx - L[1], 2 * cx - L[0], *z, LEG + 1, n, 2)
    for g in (-1, 1): V.ball(cx + g * 42, 372, 522, 17, 20, 12, LEG + (g > 0), 3)
    V.F[:int((118 - 112) / 3.6)] = np.minimum(V.F[:int((118 - 112) / 3.6)], V.F[:int((118 - 112) / 3.6)])
    P, f, lab = V.mesh(); P = smooth(P, f, 3); n = normals(P, f); n *= 1 if ((P - P.mean(0)) * n).sum() > 0 else -1
    a = np.abs(n) ** 4; d = np.where(n[:, 2] < 0, relief(P, n, fr, 4, 66, 1, 2.6, P[:, 0], 9), relief(P, n, bk, 846, 66, 1, 2.6, 969 - (P[:, 0] - cx), 9)) * a[:, 2] + relief(P, n, sd, 474, 66, 1, 2.6, P[:, 2], 9) * a[:, 0]; P = P + n * d[:, None]; n = normals(P, f); n *= 1 if ((P - P.mean(0)) * n).sum() > 0 else -1
    # bones: 0 trunk, 2-4 left arm (upper, fore, hand), 5-7 right arm, 8-9 left leg (thigh, shin), 10-11 right leg
    off = lambda x, y, z: [(x) * s, (yb - y) * s, (cz - z) * s]; J = dict(sh=off(56, 158, 561), el=off(82, 226, 560), wr=off(93, 288, 526), hip=off(33, 268, 552), kn=off(42, 374, 548), an=off(48, 470, 562), neck=off(0, 128, 556))
    ax, y = np.abs(P[:, 0] - cx), P[:, 1]; B = np.zeros((len(P), 2), int); w = np.zeros(len(P)); arm = (lab == 2) | (lab == 3); leg = (lab == 4) | (lab == 5); o = np.where(P[:, 0] > cx, 2, 5); ol = np.where(P[:, 0] > cx, 8, 10)
    near = (ax > 46) & (y > 136) & (y < 205) & (lab == 1); k = st(44, 66, ax) * st(204, 172, y); m = near; B[m, 1] = o[m]; w[m] = k[m]
    u = np.array([82 - 56, 226 - 158]) / np.hypot(26, 68); al = (ax - 56) * u[0] + (y - 158) * u[1]; L1 = np.hypot(26, 68); m = arm; B[m, 1] = o[m]; w[m] = np.maximum(st(44, 62, ax), st(190, 215, y))[m]
    m = arm & (al > L1 - 16); B[m, 0] = o[m]; B[m, 1] = o[m] + 1; w[m] = st(L1 - 16, L1 + 14, al)[m]; m = arm & (y > 272); B[m, 0] = o[m] + 1; B[m, 1] = o[m] + 2; w[m] = st(276, 298, y)[m]
    m = leg; B[m, 1] = ol[m]; w[m] = st(256, 290, y)[m]; m = leg & (y > 350); B[m, 0] = ol[m]; B[m, 1] = ol[m] + 1; w[m] = st(354, 392, y)[m]
    m = (lab == 6) & (y > 262); B[m, 1] = ol[m]; w[m] = (st(262, 400, y) * .45 * st(0, 30, ax))[m]
    body = dict(name='body', P=P, f=f, n=n, B=B, w=w)
    # the head: two of them, asleep and roaring, each from its own close-up. R = close-up pixels per pixel in the front view
    R = 3.18; hx = lambda x: cx + x / R; heads = []; cells = []
    for nm, (x0, x1), c0, jaw in (('calm', (12, 207), 107, 0), ('roar', (846, 1042), 941, 1)):
        y0, y1 = 608, 864; c = crop(A, x0, y0, x1, y1); m = N.binary_fill_holes(c.max(2) > 62); m = np.maximum.accumulate(m, 1) & np.maximum.accumulate(m[:, ::-1], 1)[:, ::-1]; m[90:] |= True; rows = np.zeros((y1 - y0, 2))
        for r in range(y1 - y0):
            q = np.where(np.diff(np.r_[0, m[r].astype(int), 0]))[0]; g = max(zip(q[::2], q[1::2]), key=lambda e: e[1] - e[0], default=(0, 0)); rows[r] = g[0] + x0 - c0, g[1] + x0 - c0
        side = [(600, 8), (604, 24), (610, 38), (616, 48), (625, 55), (640, 64), (660, 70), (675, 72), (700, 73), (720, 76), (740, 79), (765, 80), (785, 76), (800, 68), (815, 60), (830, 50), (842, 30), (852, 12)]; c_ = spread(c, N.binary_opening(m, iterations=2), 3)
        H = Vol((cx - 29, cx + 29), (70, 158), (494, 580), 1.15)
        for i, Y in enumerate(H.ys):
            v = (Y - 77.5) * R + 611; fy = lambda q: q + (0 if not jaw else (0 if q < 700 else min(34, (q - 700) * .55)))      # where the same place lies in the roaring picture
            if not 601 <= v <= 852: continue
            hw = ip(v, side) / R; top = v < 700; h2 = min(hw, 23.5)
            z0 = ip(Y, [(74, 534), (77, 522), (82, 514), (88, 511), (94, 508.5), (100, 509), (106, 511), (113, 512), (120, 511), (130, 509), (140, 510), (148, 513), (153, 520)]); z1 = ip(Y, [(74, 544), (77, 555), (82, 562), (90, 568), (100, 571), (112, 571), (122, 566), (130, 556), (140, 540), (153, 530)])
            G = lambda x, q, sx, sy, a: a * np.exp(-((H.X - hx(x)) / (sx / R)) ** 2 - ((v - q) / sy) ** 2)
            b = G(-27, 655, 17, 9, 2.6) + G(27, 655, 17, 9, 2.6) + G(0, 655, 12, 9, 1.2) - G(-33, 672, 13, 8, 2.6) - G(33, 672, 13, 8, 2.6) + G(0, 676, 8, 14, 3.4) + G(0, 694, 12, 9, 5.6) + G(-13, 697, 7, 6, 2) + G(13, 697, 7, 6, 2) + G(-42, 692, 12, 12, 1.6) + G(42, 692, 12, 12, 1.6) + G(-32, 722, 24, 13, 2.2) + G(32, 722, 24, 13, 2.2) + G(0, 715, 20, 8, 1.6) - G(0, 729, 26, 5, 1.4) * (not jaw) + G(0, 770, 30, 30, 2)
            if jaw: b = b - G(0, 741, 24, 20, 13) + G(0, 790, 32, 14, 2.5)
            a, d = hw, (z1 - z0) / 2; Z = H.Z + b * np.clip(((z0 + z1) / 2 - H.Z) / d, 0, 1); q = ((np.abs(H.X - cx) / a) ** 2.3 + (np.abs(Z - (z0 + z1) / 2) / d) ** 2.3) ** (1 / 2.3); H.put(i, np.clip((1 - q) * min(a, d), -30, 60), 1)
        P, f, _ = H.mesh(.7); P = smooth(P, f, 2); n = normals(P, f); n *= 1 if ((P - P.mean(0)) * n).sum() > 0 else -1; k = np.clip(-n[:, 2], 0, 1) ** 2
        g = c_.mean(2); h = np.clip((g - cv2.GaussianBlur(g, (0, 0), 8)) / 30, -1, 1); d = N.map_coordinates(h, [(P[:, 1] - 77.5) * R + 611 - y0, (P[:, 0] - cx) * R + c0 - x0], order=1, mode='nearest') * 1.0 * k + relief(P, n, sd, 474, 66, 1, 1., P[:, 2], 5) * np.abs(n[:, 0]) ** 4; P = P + n * d[:, None]; n = normals(P, f); n *= 1 if ((P - P.mean(0)) * n).sum() > 0 else -1
        heads.append(dict(name=nm, P=P, f=f, n=n)); cells.append((c_, cx + (x0 - c0) / R, 77.5 + (y0 - 611) / R, R))
    bkm = bk[:, ::-1]      # the back picture turned over, so that it lies like the front one
    o = sheet('finn', [(fr, 4, 66, 1), (sd, 474, 66, 1), (bkm, cx - (1092 - 969), 66, 1), *cells], 900)
    u3 = lambda c, mid, sg: [c[0] * sg / s, c[0] * mid + c[1], -c[2] / s, c[2] * yb + c[3]]   # from metres
    F_, S_, B_, C_, R_ = o; write('finn', dict(J=J, high=(yb - 77) * s, cells=dict(front=u3(F_, cx, 1), side=u3(S_, cz, -1), side2=u3(S_, cz, -1), back=u3(B_, cx, 1), calm=u3(C_, cx, 1), roar=u3(R_, cx, 1))), [body, *heads], s, cx, cz, yb)
    # a tile of his stone for the pillars: the two edges fade into each other
    t = crop(A, 1264, 612, 1412, 864).astype(np.float32); t = t[40:188]; t = t / cv2.GaussianBlur(t.mean(2), (0, 0), 30)[..., None] * 105; w = 24; h_ = t.shape[0] - w; a_ = np.linspace(0, 1, w)[:, None, None]; u = t[:h_].copy(); u[:w] = t[:w] * a_ + t[h_:] * (1 - a_); u = u.transpose(1, 0, 2); v = u[:h_].copy(); v[:w] = u[:w] * a_ + u[h_:h_ + w] * (1 - a_); cv2.imwrite(f'{OUT}/img/sten.webp', np.clip(cv2.resize(v.transpose(1, 0, 2), (512, 512), interpolation=cv2.INTER_CUBIC), 0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 84])

def nunna():
    A = read('Ref-04'); s = 1.76 / 514; cx, cz, yb = 103, 470, 600; g = lambda c: 255 * (c / 255) ** .62
    fr, sd, bk = (g(crop(A, x0, 78, x1, 606)) for x0, x1 in ((14, 192), (404, 536), (744, 912)))
    V = Vol((14, 192), (84, 602), (408, 532), 3.1); T, AR, HE = 1, 2, 4
    V.tab([(215, 61, 145, 430, 484), (236, 64, 142, 428, 484), (258, 66, 138, 426, 488), (280, 58, 147, 422, 496), (320, 50, 156, 419, 504), (400, 38, 168, 416, 513), (450, 34, 172, 414, 520), (500, 30, 176, 413, 526), (536, 28, 178, 412, 528)], T, 2.3)
    for i, y in enumerate(V.ys):         # the torn hem, and folds that grow deeper downwards
        if y > 270:
            t = np.arctan2(V.X - cx, V.Z - cz); V.F[i] += np.where(V.L[i] == T, (np.sin(t * 17) + .6 * np.sin(t * 29 + 1)) * min(1.7, (y - 270) * .012), 0)
            if y > 520: V.F[i] = np.where(y > 531 + 3.5 * np.sin(t * 13) + 3 * np.sin(t * 31 + 2), -30, V.F[i])
    V.tab([(164, 80, 126, 447, 486), (172, 66, 140, 441, 490), (180, 56, 150, 438, 491), (195, 44, 161, 432, 493), (210, 36, 169, 425, 493), (219, 31, 174, 421, 492), (222, 33, 172, 423, 491)], T, 2.3)
    V.tab([(205, 44, 66, 446, 482), (220, 41, 62, 447, 481), (250, 34, 60, 446, 481), (290, 25, 57, 437, 481), (312, 19, 54, 429, 479)], AR, 2.4, 2, cx); V.tab([(310, 20, 52, 430, 476), (328, 20, 50, 430, 472)], AR, 2.4, 0, cx); V.tab([(322, 28, 49, 425, 450), (342, 29, 50, 423, 447), (358, 38, 48, 428, 441)], AR, 2.4, 0, cx)
    V.tab([(86, 92, 114, 448, 474), (89, 84, 122, 446, 484), (96, 79, 127, 447, 492), (108, 78, 130, 452, 497), (120, 76, 132, 456, 501), (140, 70, 138, 463, 504), (160, 62, 145, 470, 507), (176, 54, 152, 478, 511), (200, 50, 156, 483, 515), (222, 48, 158, 486, 519), (240, 50, 156, 492, 522), (258, 56, 150, 508, 524)], HE, 2.2)
    V.tab([(530, 61, 86, 463, 498), (558, 59, 86, 461, 499), (572, 56, 86, 440, 500), (582, 53, 86, 427, 501), (600, 52, 87, 423, 501)], 5, 2.8, 0, cx)
    for x, y, r in ((131, 274, 7.4), (132, 293, 6.4), (133, 342, 6.2)): V.ball(x, y, ip(y, [(258, 427), (280, 424), (342, 420)]), r, r, r, T)
    for i, y in enumerate(V.ys):
        if 368 <= y <= 374: V.sl(i, 123, 143, 411, 420, T, 4)
        if 353 <= y <= 399: V.sl(i, 129.5, 137, 411, 420, T, 4)
        if 252 <= y <= 264: V.sl(i, 64, 140, 424, 490, T, 2.3)
    P, f, lab = V.mesh(.6); P = smooth(P, f, 2); n = normals(P, f); n *= 1 if ((P - P.mean(0)) * n).sum() > 0 else -1; side = ((lab == 1) & (P[:, 1] > 222) & (P[:, 1] < 420)).astype(int)
    # bones: 0 body, 1-2 left arm (upper, fore), 3-4 right arm. The weights are softened over the surface, so that the cloth between arm and body hangs like a wide sleeve
    off = lambda x, y, z: [x * s, (yb - y) * s, (cz - z) * s]; J = dict(sh=off(42, 192, 464), el=off(57, 264, 463), wr=off(66, 322, 448), neck=[0, (yb - 152) * s, (cz - 466) * s])
    ax, y = np.abs(P[:, 0] - cx), P[:, 1]; arm = (lab == 2) | (lab == 3); up = np.where(arm, st(198, 226, y), np.where((lab == 1) & (y < 226), .85 * st(40, 66, ax) * st(176, 212, y), 0)); fo = np.where(arm, st(246, 282, y), 0)
    import scipy.sparse as sp; e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); A_ = sp.coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(len(P),) * 2).tocsr(); A_.data[:] = 1; d_ = np.asarray(A_.sum(1)).ravel()
    for _ in range(5): up, fo = (A_ @ up) / d_, (A_ @ fo) / d_
    o_ = np.where(P[:, 0] > cx, 1, 3); B = np.zeros((len(P), 2), int); low = fo > .004; B[:, 1] = o_; w = up.copy(); B[low, 0] = o_[low]; B[low, 1] = o_[low] + 1; w[low] = fo[low]
    body = dict(name='body', P=P, f=f, n=n, side=side, B=B, w=np.clip(w, 0, 1))
    # the face: the close-up straightened (both eyes and the chin put where they are in the front view), the neck with its tattoos put in below
    C = A[:448, 1484:1770]; off = np.float32([1484, 0]); K = 6; hx0, hy0, hw_, hh_ = 66, 80, 74, 104; to = lambda x, y: [(x - hx0) * K, (y - hy0) * K]
    M1 = cv2.getAffineTransform(np.float32([[1580, 188], [1677, 170], [1643, 333]]) - off, np.float32([to(93.2, 122), to(112.8, 122), to(103, 152.8)])); M2 = cv2.getAffineTransform(np.float32([[1578, 350], [1724, 350], [1645, 436]]) - off, np.float32([to(86.5, 156.5), to(119.5, 156.5), to(103, 178)]))
    C = C.copy(); e_ = np.zeros(C.shape[:2], np.float32); cv2.ellipse(e_, (1582 - 1484, 191), (17, 8), -8, 0, 360, 1, -1); cv2.ellipse(e_, (1681 - 1484, 171), (14, 7), -10, 0, 360, .45, -1); e_ = cv2.GaussianBlur(e_, (0, 0), 1.6)[..., None]; C = C * (1 - e_) + e_ * np.float32([226, 224, 226])      # blind white eyes, as in the drawing
    sz = (hw_ * K, hh_ * K); h1, h2 = (cv2.warpAffine(C, m, sz, flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE) for m in (M1, M2)); Y, X = np.mgrid[0:sz[1], 0:sz[0]].astype(np.float32) / K; X += hx0; Y += hy0; jaw = 153.6 - 11 * (np.abs(X - cx) / 17) ** 2.3; k = np.where(np.abs(X - cx) < 20, st(-.4, .4, Y - jaw), st(-1, 1, Y - 146)); hd = h1 * (1 - k[..., None]) + h2 * k[..., None]; hd = 255 * (np.clip(hd, 0, 255) / 255) ** .86
    # the scream, from the faces on Ref-12: only the face itself is changed, the chin 7 lower. Coloured like the calm one
    D = read('Ref-12'); M3 = cv2.getAffineTransform(np.float32([[455, 728], [498, 726.5], [480.5, 812]]), np.float32([to(93.2, 122), to(112.8, 122), to(103, 159.8)])); sc = cv2.warpAffine(D, M3, sz, flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE); sc = 255 * (np.clip(sc, 0, 255) / 255) ** .86
    face = (np.hypot((X - cx) / 15, (Y - 128) / 12) < 1); sc = (sc - sc[face].mean(0)) * np.minimum(hd[face].std(0) / sc[face].std(0), 1.15) + hd[face].mean(0); sc += (sc - cv2.GaussianBlur(sc, (0, 0), 3)) * .9; fine = hd - cv2.GaussianBlur(hd, (0, 0), 2.2); q_ = np.maximum(np.hypot((X - cx) / 19.5, np.where(Y < 136, (Y - 136) / 24, (Y - 136) / 25.5)), 0); mk = st(1.0, .9, q_)[..., None]
    sc = np.clip(sc + np.random.default_rng(3).normal(0, 3, sc.shape[:2])[..., None], 0, 255) * mk + hd * (1 - mk)
    w1 = lambda x, y: (lambda p: (p[0] / K + hx0, p[1] / K + hy0))(M1 @ np.float32([x - 1484, y, 1]))
    H = Vol((70, 138), (88, 180), (420, 492), 1.05)
    for i, y in enumerate(H.ys):
        G = lambda x, q, sx, sy, a: a * np.exp(-((H.X - cx - x) / sx) ** 2 - ((y - q) / sy) ** 2)
        if 92 <= y <= 156:
            hw = ip(y, [(92, 13), (97, 18.5), (104, 21.4), (114, 21.6), (124, 21), (132, 20), (140, 18), (146, 15), (150, 11.5), (153, 8), (156, 3)]); z0 = ip(y, [(92, 447), (97, 439), (104, 435), (110, 434.4), (118, 434), (126, 434.6), (134, 434.6), (142, 434), (148, 434), (152, 435.5), (156, 442)]); z1 = ip(y, [(92, 470), (100, 482), (125, 484), (140, 478), (148, 466), (156, 452)])
            b = G(0, 117, 14, 4, .8) - G(-9.6, 122, 5.2, 3.2, 2.4) - G(9.6, 122, 5.2, 3.2, 2.4) + G(-9.6, 122, 3.6, 2, 1.1) + G(9.6, 122, 3.6, 2, 1.1) + G(0, 127, 2.5, 6, 2.6) + G(0, 133.2, 3, 3.1, 4.8) + G(-3.3, 134.6, 1.8, 1.8, 1.5) + G(3.3, 134.6, 1.8, 1.8, 1.5) + G(-12, 131, 6, 6, 1) + G(12, 131, 6, 6, 1) + G(0, 141, 6, 1.9, 2.1) + G(0, 145.2, 5.2, 1.9, 2.1) - G(0, 143, 6, .8, .9) - G(0, 148.4, 5, 1.4, .7) + G(0, 151.4, 5, 2.4, 1.6)
            c, d = 458, 458 - z0; Z = H.Z + b * np.clip((c - H.Z) / d * 1.6, 0, 1); q = np.where(Z < c, ((np.abs(H.X - cx) / hw) ** 2.25 + (np.abs(Z - c) / d) ** 2.25) ** (1 / 2.25), ((np.abs(H.X - cx) / hw) ** 2.2 + (np.abs(Z - c) / max(z1 - c, 1)) ** 2.2) ** (1 / 2.2)); H.put(i, np.clip((1 - q) * min(hw, d), -30, 60), 1)
            lim = 111.5 + 24 * (np.abs(H.X - cx) / 21) ** 3; 
            if y < 140: H.F[i] += np.where((y < lim) & (H.L[i] == 1), 1.1, 0)        # the white band
    H.tab([(142, 87, 119, 452, 480), (152, 86.4, 119.6, 451, 480), (166, 86, 120, 449, 482)], 1, 2.1); H.tab([(157.5, 83.6, 122.4, 448.5, 482), (164, 83, 123, 447, 484), (168, 80, 126, 445, 486), (173, 73, 133, 441, 488), (178, 67, 139, 438, 490)], 1, 2.15)
    for (bx, by), (tx, ty), g_ in ((w1(1530, 116), w1(1511, 70), -1), (w1(1704, 88), w1(1700, 38), 1)):
        for t in np.linspace(0, 1, 22): r = 4.6 * (1 - t) ** .8 + .5; H.ball(bx + (tx - bx) * t ** 1.3 + g_ * 2.2 * np.sin(t * np.pi), by + (ty - by) * t, 443 - 2.5 * np.sin(t * 2.2), r, r, r, 1)
    for x, y in (w1(1543, 281), w1(1738, 245)): H.ball(x, y, 451, 2.9, 4, 1.7, 1); H.ball(x, y - 6, 454, 2.2, 5.5, 2.6, 1)
    P, f, lab = H.mesh(.55); P = smooth(P, f, 1); n = normals(P, f); n *= 1 if ((P - P.mean(0)) * n).sum() > 0 else -1; head = dict(name='calm', P=P, f=f, n=n)
    sd2 = sd.copy(); t = sd[362 - 78:506 - 78, :80]; sd2[222 - 78:222 - 78 + 144, 16:80] = np.minimum(t[:, 16:80], 90); sd2[222 - 78 + 130:222 - 78 + 144, 16:80] = sd2[222 - 78 + 130:222 - 78 + 144, 16:80]
    o = sheet('nunna', [(fr, 14, 78, 1), (sd, 404, 78, 1), (sd2, 404, 78, 1), (bk[:, ::-1], cx - (912 - 833), 78, 1), (hd, hx0, hy0, K), (sc, hx0, hy0, K)], 1056, 90)
    u3 = lambda c, mid, sg: [c[0] * sg / s, c[0] * mid + c[1], -c[2] / s, c[2] * yb + c[3]]; write('nunna', dict(J=J, high=(yb - 86) * s, cells=dict(front=u3(o[0], cx, 1), side=u3(o[1], cz, -1), side2=u3(o[2], cz, -1), back=u3(o[3], cx, 1), calm=u3(o[4], cx, 1), scream=u3(o[5], cx, 1))), [body, head], s, cx, cz, yb)
for f in (finn, nunna):
    if len(sys.argv) < 3 or sys.argv[2] == f.__name__: f()
