# python3 -I verktyg/dorrar.py <folder with 067.bin 069.bin 062.bin> <img folder>: doors without their own colour (it comes from the game) with masks (red: painted wood, green: glass), and grey roof tiles
import sys, numpy as np, cv2
S, O = sys.argv[1:3]; rd = lambda n: cv2.imread(f'{S}/{n}.bin', cv2.IMREAD_UNCHANGED)
out = np.zeros((768, 1024, 3), np.uint8)
for i, (n, (x0, y0, x1, y1)) in enumerate([('067', (341, 119, 895, 1178)), ('069', (356, 103, 898, 1199))]):
    a = rd(n)[y0:y1, x0:x1, :3]; hsv = cv2.cvtColor(a, cv2.COLOR_BGR2HSV).astype(int); h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    paint = ((h > 95) & (h < 125) & (s > 62)) if i == 0 else (((h > 165) | (h < 8)) & (s > 95))
    glass = np.zeros(a.shape[:2], np.uint8)
    if i: # the nine panes
        H, W = glass.shape
        for gx in range(3):
            for gy in range(3): glass[int(H*(.0735+.146*gy)):int(H*(.0735+.146*gy)+H*.125), int(W*(.147+.249*gx)):int(W*(.147+.249*gx)+W*.205)] = 255
    m = paint.astype(np.uint8) * 255
    if i == 0: m[v < 60] = 255   # dark joints between the boards
    m = cv2.medianBlur(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)), 7); m[glass > 0] = 0
    if i == 0: # corners outside the arch
        pass
    g = a.astype(np.float32).max(2); g = np.clip(g / np.percentile(g[m > 0], 60) * 135, 0, 255)
    k = (m / 255.)[..., None]; b = a * (1 - k) + g[..., None] * k
    out[:, i*384:(i+1)*384] = cv2.resize(b.astype(np.uint8), (384, 768), interpolation=cv2.INTER_AREA)
    mk = np.zeros(a.shape, np.uint8); mk[..., 2] = m; mk[..., 1] = glass
    out[i*384:(i+1)*384, 768:960] = cv2.resize(mk, (192, 384), interpolation=cv2.INTER_AREA)
cv2.imwrite(f'{O}/dorrar.webp', out, [cv2.IMWRITE_WEBP_QUALITY, 82])
t = cv2.resize(rd('062')[..., :3], (512, 512), interpolation=cv2.INTER_AREA).astype(np.float32); g = t.max(2)
g = g / cv2.GaussianBlur(g, (0, 0), 60) * 205; cv2.imwrite(f'{O}/roof.webp', np.clip(g, 0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 72])
