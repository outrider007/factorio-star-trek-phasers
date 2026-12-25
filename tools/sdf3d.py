"""Tiny numpy SDF ray-marcher for Factorio-style entity sprites.

Projection (oblique, Factorio-like): ground plane is not squashed, height goes straight up:
    screen_x = x,  screen_y = y - A * z          (units: tiles, 64 px per tile at HR)
Light comes from the top-left (north-west), so shadows fall to the east / south-east.
"""
import numpy as np

A = 0.85                                              # how much 1 tile of height moves up on screen
PX = 64                                               # HR pixels per tile
LIGHT = np.array([-0.9, -0.35, 1.0]); LIGHT /= np.linalg.norm(LIGHT)
VIEW = np.array([0.0, A, 1.0]); VIEW /= np.linalg.norm(VIEW)
RAY = -VIEW                                           # march direction (into the scene)
HALF = (LIGHT + VIEW) / np.linalg.norm(LIGHT + VIEW)

# ----------------------------------------------------------------------------- noise
_rng = np.random.default_rng(1234)
_LAT = _rng.random((32, 32, 32)).astype(np.float32)


def vnoise(P, freq=1.0, stretch=(1, 1, 1)):
    """3D value noise in [0,1], trilinear. P: (n,3)."""
    q = P * freq * np.asarray(stretch, np.float32)
    i = np.floor(q).astype(np.int64)
    f = q - i
    f = f * f * (3 - 2 * f)
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
                out = out + w * _LAT[(i[:, 0] + dx) % 32, (i[:, 1] + dy) % 32, (i[:, 2] + dz) % 32]
    return out


def fbm(P, freq=1.0, octaves=3, stretch=(1, 1, 1)):
    s, a, tot = 0, 1.0, 0
    for o in range(octaves):
        s = s + a * vnoise(P + o * 17.3, freq * 2 ** o, stretch)
        tot += a
        a *= 0.5
    return s / tot


# ----------------------------------------------------------------------------- primitives (P: (n,3))
def _len2(x, y):
    return np.sqrt(x * x + y * y)


def cyl(P, c, r, h0, h1, rr=0.0):
    """Vertical capped cylinder, radius r, z from h0 to h1, edge rounding rr."""
    q = P - np.asarray([c[0], c[1], (h0 + h1) / 2], np.float32)
    d1 = _len2(q[:, 0], q[:, 1]) - (r - rr)
    d2 = np.abs(q[:, 2]) - ((h1 - h0) / 2 - rr)
    return np.minimum(np.maximum(d1, d2), 0) + _len2(np.maximum(d1, 0), np.maximum(d2, 0)) - rr


def cone(P, c, r0, r1, h0, h1):
    """Vertical capped cone (frustum): radius r0 at z=h0, r1 at z=h1."""
    q = P - np.asarray([c[0], c[1], (h0 + h1) / 2], np.float32)
    h = (h1 - h0) / 2
    qx, qy = _len2(q[:, 0], q[:, 1]), q[:, 2]
    k1 = np.array([r1, h]); k2 = np.array([r1 - r0, 2 * h])
    cax = qx - np.minimum(qx, np.where(qy < 0, r0, r1)); cay = np.abs(qy) - h
    t = np.clip(((k1[0] - qx) * k2[0] + (k1[1] - qy) * k2[1]) / (k2 @ k2), 0, 1)
    cbx = qx - k1[0] + k2[0] * t; cby = qy - k1[1] + k2[1] * t
    s = np.where((cbx < 0) & (cay < 0), -1.0, 1.0)
    return s * np.sqrt(np.minimum(cax * cax + cay * cay, cbx * cbx + cby * cby))


def local(P, c, ang):
    """Point in a frame rotated about z: u along direction `ang` (0 = north, clockwise), v to its right."""
    q = P - np.asarray(c, np.float32)
    s, co = np.sin(ang), np.cos(ang)
    u = q[:, 0] * s - q[:, 1] * co
    v = q[:, 0] * co + q[:, 1] * s
    return u, v, q[:, 2]


def box(P, c, b, ang=0.0, rr=0.0):
    """Box with half extents b=(along, across, up) rotated to direction `ang`."""
    u, v, w = local(P, c, ang)
    dx = np.abs(u) - (b[0] - rr); dy = np.abs(v) - (b[1] - rr); dz = np.abs(w) - (b[2] - rr)
    outside = np.sqrt(np.maximum(dx, 0) ** 2 + np.maximum(dy, 0) ** 2 + np.maximum(dz, 0) ** 2)
    return outside + np.minimum(np.maximum(dx, np.maximum(dy, dz)), 0) - rr


def hcyl(P, c, ang, r, u0, u1, rr=0.0):
    """Horizontal cylinder along direction `ang`, from u0 to u1 (measured from c)."""
    u, v, w = local(P, c, ang)
    d1 = _len2(v, w) - (r - rr)
    d2 = np.abs(u - (u0 + u1) / 2) - ((u1 - u0) / 2 - rr)
    return np.minimum(np.maximum(d1, d2), 0) + _len2(np.maximum(d1, 0), np.maximum(d2, 0)) - rr


def torus(P, c, R, r):
    q = P - np.asarray(c, np.float32)
    return _len2(_len2(q[:, 0], q[:, 1]) - R, q[:, 2]) - r


def sphere(P, c, r):
    return np.linalg.norm(P - np.asarray(c, np.float32), axis=1) - r


def ellipsoid(P, c, rad):
    q = (P - np.asarray(c, np.float32))
    rad = np.asarray(rad, np.float32)
    k0 = np.linalg.norm(q / rad, axis=1)
    k1 = np.linalg.norm(q / (rad * rad), axis=1)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-6)


def octagon(P, c, R, h0, h1, rr=0.0):
    """Vertical octagonal prism, apothem R (approximate SDF, fine for marching)."""
    q = P - np.asarray([c[0], c[1], 0], np.float32)
    ax, ay = np.abs(q[:, 0]), np.abs(q[:, 1])
    d_oct = np.maximum(np.maximum(ax, ay), (ax + ay) * 0.70710678) - (R - rr)
    d_z = np.abs(q[:, 2] - (h0 + h1) / 2) - ((h1 - h0) / 2 - rr)
    return np.minimum(np.maximum(d_oct, d_z), 0) + _len2(np.maximum(d_oct, 0), np.maximum(d_z, 0)) - rr


# ----------------------------------------------------------------------------- renderer
class Scene:
    """Scene = list of (sdf_fn(P)->d, material_name). Materials: dict name -> props."""

    def __init__(self, materials):
        self.items = []
        self.materials = materials
        self.names = list(materials.keys())

    def add(self, fn, mat):
        self.items.append((fn, self.names.index(mat)))

    def eval(self, P):
        ds = np.stack([fn(P) for fn, _ in self.items])
        k = np.argmin(ds, axis=0)
        mats = np.array([m for _, m in self.items])[k]
        return ds[k, np.arange(len(k))], mats

    def dist(self, P):
        d = None
        for fn, _ in self.items:
            x = fn(P)
            d = x if d is None else np.minimum(d, x)
        return d


def _march(scene, O, D, tmax, steps=110, eps=1e-3):
    n = len(O)
    t = np.zeros(n, np.float32)
    hit = np.zeros(n, bool)
    alive = np.ones(n, bool)
    for _ in range(steps):
        idx = np.nonzero(alive)[0]
        if len(idx) == 0:
            break
        P = O[idx] + D[idx] * t[idx, None] if D.ndim == 2 else O[idx] + D * t[idx, None]
        d = scene.dist(P)
        t[idx] += d * 0.8
        h = d < eps
        hit[idx[h]] = True
        alive[idx[h]] = False
        alive[idx[t[idx] > tmax]] = False
    return t, hit


def _normal(scene, P, e=2e-3):
    ex = np.array([e, 0, 0], np.float32); ey = np.array([0, e, 0], np.float32); ez = np.array([0, 0, e], np.float32)
    n = np.stack([scene.dist(P + ex) - scene.dist(P - ex),
                  scene.dist(P + ey) - scene.dist(P - ey),
                  scene.dist(P + ez) - scene.dist(P - ez)], axis=1)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)


def _ao(scene, P, N):
    occ, w = 0.0, 1.0
    for i in range(1, 6):
        h = 0.012 * i * i
        occ = occ + w * np.maximum(0, h - scene.dist(P + N * h))
        w *= 0.6
    return np.clip(1 - 3.2 * occ, 0, 1)


def _soft_shadow(scene, P, steps=40, tmax=2.5):
    res = np.ones(len(P), np.float32)
    t = np.full(len(P), 0.02, np.float32)
    for _ in range(steps):
        d = scene.dist(P + LIGHT * t[:, None])
        res = np.minimum(res, 10 * d / t)
        t += np.clip(d, 0.01, 0.15)
    return np.clip(res, 0, 1)


def render(scene, W, H, origin, ss=2, shade_fn=None, zmax=2.0, glow_scale=1.0):
    """Render scene into an RGBA sprite (W x H HR px) whose ground point (0,0,0) is at pixel `origin`.
    Returns (rgba uint8, glow rgba uint8)."""
    w, h = W * ss, H * ss
    xs = (np.arange(w) + 0.5) / ss - origin[0]
    ys = (np.arange(h) + 0.5) / ss - origin[1]
    sx, sy = np.meshgrid(xs / PX, ys / PX)
    sx, sy = sx.ravel().astype(np.float32), sy.ravel().astype(np.float32)
    # ray origin: high above, on the line that projects to (sx, sy)
    O = np.stack([sx, sy + A * zmax, np.full_like(sx, zmax)], axis=1)
    D = RAY.astype(np.float32)
    tmax = (zmax + 0.6) / D[2] * -1 if D[2] < 0 else 10
    t, hit = _march(scene, O, np.broadcast_to(D, O.shape), tmax=abs(tmax))
    rgb = np.zeros((len(sx), 3), np.float32)
    glow = np.zeros((len(sx), 3), np.float32)
    idx = np.nonzero(hit)[0]
    if len(idx):
        P = O[idx] + D * t[idx, None]
        N = _normal(scene, P)
        _, mats = scene.eval(P)
        ao = _ao(scene, P, N)
        sh = _soft_shadow(scene, P + N * 0.004)
        col = np.zeros((len(idx), 3), np.float32)
        spec_k = np.zeros(len(idx), np.float32); spec_p = np.ones(len(idx), np.float32)
        emis = np.zeros((len(idx), 3), np.float32)
        for mi, name in enumerate(scene.names):
            sel = mats == mi
            if not sel.any():
                continue
            m = scene.materials[name]
            c = np.tile(np.asarray(m["color"], np.float32), (sel.sum(), 1))
            em_mult = 1.0
            if shade_fn:
                c = shade_fn(name, P[sel], N[sel], c)
                if isinstance(c, tuple):
                    c, em_mult = c
            col[sel] = c
            spec_k[sel] = m.get("spec", 0.3); spec_p[sel] = m.get("shine", 20)
            if "emissive" in m:
                em_mult = np.asarray(em_mult, np.float32).reshape(-1, 1) if np.ndim(em_mult) else em_mult
                emis[sel] = np.asarray(m["emissive"], np.float32) * em_mult
        ndl = np.clip(N @ LIGHT, 0, 1)
        sky = 0.30 + 0.22 * N[:, 2]                       # hemisphere ambient
        bounce = 0.10 * np.clip(-N[:, 2], 0, 1)           # ground bounce on undersides
        diff = ndl * sh * 0.8
        spec = spec_k * np.clip(N @ HALF, 0, 1) ** spec_p * sh
        lit = col * (sky * ao + diff + bounce)[:, None] / 255 + spec[:, None]
        rgb[idx] = lit * 255
        glow[idx] = emis * glow_scale
    a = hit.astype(np.float32)
    rgb = rgb.reshape(h, w, 3); a = a.reshape(h, w); glow = glow.reshape(h, w, 3)
    return _down(rgb, a, ss), _down_glow(glow, ss)


def render_shadow(scene, W, H, origin, ss=2):
    """Ground shadow (black, alpha) cast by the scene onto z=0, same pixel mapping as render()."""
    w, h = W * ss, H * ss
    xs = (np.arange(w) + 0.5) / ss - origin[0]
    ys = (np.arange(h) + 0.5) / ss - origin[1]
    gx, gy = np.meshgrid(xs / PX, ys / PX)
    P = np.stack([gx.ravel(), gy.ravel(), np.zeros(gx.size)], axis=1).astype(np.float32)
    t, hit = _march(scene, P + LIGHT * 0.005, np.broadcast_to(LIGHT.astype(np.float32), P.shape), tmax=3.0, steps=80)
    a = hit.astype(np.float32).reshape(h, w)
    rgb = np.zeros((h, w, 3), np.float32)
    return _down(rgb, a, ss)


def _down(rgb, a, ss):
    from PIL import Image
    h, w = a.shape
    # premultiplied box downsample
    pre = rgb * a[..., None]
    pre = pre.reshape(h // ss, ss, w // ss, ss, 3).mean(axis=(1, 3))
    al = a.reshape(h // ss, ss, w // ss, ss).mean(axis=(1, 3))
    col = np.where(al[..., None] > 0, pre / np.maximum(al[..., None], 1e-6), 0)
    out = np.dstack([np.clip(col, 0, 255), np.clip(al * 255, 0, 255)]).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def _down_glow(glow, ss):
    from PIL import Image, ImageFilter
    h, w, _ = glow.shape
    g = glow.reshape(h // ss, ss, w // ss, ss, 3).mean(axis=(1, 3))
    img = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8), "RGB")
    bloom = np.asarray(img.filter(ImageFilter.GaussianBlur(5)), np.float32) * 1.4
    core = np.asarray(img, np.float32)
    tot = np.clip(core + bloom, 0, 255)
    alpha = np.clip(tot.max(axis=2), 0, 255)
    # additive sprites: colour carries the light, alpha mirrors brightness
    return Image.fromarray(np.dstack([tot, alpha]).astype(np.uint8), "RGBA")
