"""read Blender's uncompressed multilayer (multi-part) EXR in numpy: {channel: H x W float32}"""
import numpy as np, struct
SZ = {1: 2, 2: 4, 0: 4}; TY = {1: np.float16, 2: np.float32, 0: np.uint32}
def read(p, skip=('Noisy',)):
    b = open(p, 'rb').read(); multi = bool(struct.unpack_from('<i', b, 4)[0] & 0x1000); i = 8; parts = []
    while True:
        if b[i] == 0: i += 1; break
        at = {}
        while b[i]:
            j = b.index(0, i); n = b[i:j].decode(); i = j + 1; j = b.index(0, i); i = j + 1; sz = struct.unpack_from('<i', b, i)[0]; i += 4; at[n] = b[i:i + sz]; i += sz
        i += 1; c = at['channels']; k = 0; ch = []
        while c[k]: j = c.index(0, k); ch.append((c[k:j].decode(), struct.unpack_from('<i', c, j + 1)[0])); k = j + 17
        assert at['compression'][0] == 0, 'use codec NONE'; x0, y0, x1, y1 = struct.unpack('<4i', at['dataWindow']); parts.append((ch, x1 - x0 + 1, y1 - y0 + 1))
        if not multi: break
    r = {}; hd = 12 if multi else 8; tab = []
    for ch, W, H in parts: tab.append(np.frombuffer(b, np.int64, H, i)); i += 8 * H
    for (ch, W, H), o in zip(parts, tab):
        if any(s in ch[0][0] for s in skip): continue
        line = sum(SZ[t] for _, t in ch) * W; assert (np.diff(o) == line + hd).all(); A = np.frombuffer(b, np.uint8, H * (line + hd), int(o[0])).reshape(H, line + hd)[:, hd:]; k = 0
        for n, t in ch: s = SZ[t] * W; r['.'.join(n.split('.')[1:])] = np.ascontiguousarray(A[:, k:k + s]).view(TY[t]).astype(np.float32); k += s
    return r
def layers(p):
    """colour (linear), depth in metres, vectors (H, W, 4)"""
    r = read(p); g = lambda n, c: np.ascontiguousarray(np.stack([r[f'{n}.{x}'] for x in c], -1)); return np.nan_to_num(g('Combined', 'RGB')), np.ascontiguousarray(np.minimum(r['Depth.Z'], 5000.)), (g('Vector', 'XYZW') if 'Vector.X' in r else None)
