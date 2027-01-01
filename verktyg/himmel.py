# Makes the game's sky pictures from an equirectangular .hdr: only the half above the horizon is kept.
# python verktyg/himmel.py in.hdr   ->  src/img/himmel_2k.hdr (computer), src/img/himmel_1k.hdr (phone)
# The picture in use: "Kloofendal 48d Partly Cloudy (Pure Sky)", Poly Haven, CC0, https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky
import sys, os
import numpy as np

def read(f):
    b = open(f, 'rb').read(); i = b.index(b'\n\n') + 2; j = b.index(b'\n', i); s = b[i:j].split(); h, w = int(s[1]), int(s[3]); p = j + 1
    o = np.zeros((h, 4, w), np.uint8)
    for y in range(h):
        p += 4
        for c in range(4):
            x = 0
            while x < w:
                n = b[p]; p += 1
                if n > 128: n -= 128; o[y, c, x:x + n] = b[p]; p += 1
                else: o[y, c, x:x + n] = np.frombuffer(b, np.uint8, n, p); p += n
                x += n
    o = o.transpose(0, 2, 1); return o[..., :3] * np.exp2(o[..., 3:].astype(np.float64) - 136)

def pack(row):
    out = bytearray(); i = 0; n = len(row); lit = i
    def flush(e):
        nonlocal lit
        while lit < e: k = min(128, e - lit); out.append(k); out.extend(row[lit:lit + k]); lit += k
    while i < n:
        k = i
        while k < n and k - i < 127 and row[k] == row[i]: k += 1
        if k - i >= 4: flush(i); out += bytes((128 + k - i, row[i])); i = lit = k
        else: i += 1
    flush(n); return out

def write(f, c):
    h, w, _ = c.shape; m = c.max(2); e = np.where(m > 1e-32, np.floor(np.log2(np.maximum(m, 1e-32))) + 1, -128)
    o = np.dstack([np.clip(c * np.exp2(8 - e)[..., None], 0, 255), e + 128]).astype(np.uint8)
    b = bytearray(f'#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y {h} +X {w}\n'.encode())
    for y in range(h):
        b += bytes((2, 2, w >> 8, w & 255))
        for k in range(4): b += pack(o[y, :, k].tobytes())
    open(f, 'wb').write(b)

if __name__ == '__main__':
    c = read(sys.argv[1]); c = c[:len(c) // 2]; d = os.path.join(os.path.dirname(__file__), '../src/img/')
    for n, q in (('2k', c), ('1k', c.reshape(len(c) // 2, 2, -1, 2, 3).mean((1, 3)))):
        write(d + f'himmel_{n}.hdr', q); r = read(d + f'himmel_{n}.hdr'); assert np.allclose(r, q, rtol=.02, atol=q.max(2, keepdims=True) / 64), n; print(n, q.shape, os.path.getsize(d + f'himmel_{n}.hdr'))
