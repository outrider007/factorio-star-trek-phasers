#!/usr/bin/env python3
"""Renders the phaser tower (3D SDF model) into Factorio sprite sheets.

Outputs graphics/entity/tower/*.png and config/tower_emitter.lua (beam start position + sprite shifts).
Run:  python3 tools/gen_tower.py [--preview] [--quick]
Model: octagonal Starfleet-grey platform, telescopic column, saucer head with a ship-style phaser array
strip around the rim (glows when powered), sensor dome, emitter arm with a copper emitter.
"""
import math
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
import sdf3d as S  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "graphics", "entity", "tower")
FW, FH = 192, 192          # head/base frame (HR px)
SW = 256                   # shadow frame width
ORIGIN = (96, 124)         # ground centre of the entity inside every frame
QUICK = "--quick" in sys.argv
SS = 1 if QUICK else 2

MATS = {
    "hull":    {"color": (134, 134, 130), "spec": 0.22, "shine": 24},
    "hull_dk": {"color": (88, 89, 91), "spec": 0.28, "shine": 30},
    "metal":   {"color": (66, 68, 72), "spec": 0.45, "shine": 40},
    "copper":  {"color": (186, 118, 58), "spec": 0.6, "shine": 50},
    "rubber":  {"color": (46, 45, 45), "spec": 0.05, "shine": 8},
    "strip":   {"color": (70, 48, 34), "spec": 0.7, "shine": 70, "emissive": (255, 236, 205)},
    "lens":    {"color": (60, 40, 30), "spec": 0.9, "shine": 90, "emissive": (255, 245, 225)},
    "led":     {"color": (90, 70, 30), "spec": 0.5, "shine": 40, "emissive": (255, 200, 110)},
    "led_on":  {"color": (255, 190, 90), "spec": 0.5, "shine": 40},          # baked lit LED (base sprite)
    "scorch":  {"color": (40, 36, 34), "spec": 0.05, "shine": 8},
}

# ----------------------------------------------------------------------------- geometry
BASE_TOP = 0.27


def add_base(sc, broken=False):
    sc.add(lambda P: S.octagon(P, (0, 0), 0.93, 0.0, 0.07, 0.02), "metal")                      # skirt
    sc.add(lambda P: S.octagon(P, (0, 0), 0.86, 0.06, BASE_TOP, 0.025), "hull")                 # platform
    sc.add(lambda P: S.cyl(P, (0, 0), 0.6, BASE_TOP - 0.02, BASE_TOP + 0.035, 0.012), "hull_dk")   # turntable ring
    sc.add(lambda P: S.cyl(P, (0, 0), 0.42, BASE_TOP, BASE_TOP + 0.05, 0.01), "metal")
    for k in range(8):                                                                         # corner bolts
        a = (k + 0.5) * math.pi / 4
        c = (0.76 * math.sin(a), -0.76 * math.cos(a))
        sc.add(lambda P, c=c: S.cyl(P, c, 0.038, BASE_TOP - 0.01, BASE_TOP + 0.025, 0.008), "metal")
    # power conduits along the front-left face + junction box with status LED
    sc.add(lambda P: S.box(P, (-0.52, 0.56, 0.17), (0.11, 0.17, 0.1), math.pi / 4, 0.015), "hull_dk")
    sc.add(lambda P: S.sphere(P, (-0.44, 0.7, 0.2), 0.022), "led_on")
    sc.add(lambda P: S.hcyl(P, (0.05, 0.9, 0.08), math.pi / 2, 0.035, -0.45, 0.45, 0.01), "rubber")
    sc.add(lambda P: S.hcyl(P, (0.9, 0.05, 0.08), math.pi, 0.035, -0.45, 0.45, 0.01), "rubber")
    if broken:
        sc.add(lambda P: S.cyl(P, (0.15, -0.1), 0.35, BASE_TOP - 0.02, BASE_TOP + 0.02, 0.01), "scorch")


def add_head(sc, ang, s=1.0):
    """Head at direction `ang` (radians, 0 = north, clockwise); s = 0 folded .. 1 raised."""
    zs = BASE_TOP + 0.04 + 0.2 * s                      # saucer bottom
    arm = 0.22 + 0.4 * s                                # emitter arm reach
    # telescopic column (two stages)
    sc.add(lambda P: S.cyl(P, (0, 0), 0.2, BASE_TOP, zs + 0.02, 0.02), "metal")
    if s > 0.3:
        sc.add(lambda P: S.torus(P, (0, 0, BASE_TOP + 0.06 + 0.15 * s), 0.2, 0.02), "hull_dk")
    # saucer: underside cone, rim band with the phaser array strip, top plate
    sc.add(lambda P: S.cone(P, (0, 0), 0.24, 0.58, zs, zs + 0.1), "hull_dk")
    sc.add(lambda P: S.cyl(P, (0, 0), 0.6, zs + 0.09, zs + 0.15, 0.015), "hull_dk")
    sc.add(lambda P: S.torus(P, (0, 0, zs + 0.12), 0.6, 0.026), "strip")
    sc.add(lambda P: S.cyl(P, (0, 0), 0.575, zs + 0.14, zs + 0.2, 0.025), "hull")
    # sensor dome with a forward-looking sensor
    sc.add(lambda P: S.ellipsoid(P, (0, 0, zs + 0.19), (0.25, 0.25, 0.14)), "hull_dk")
    fx, fy = math.sin(ang), -math.cos(ang)
    sc.add(lambda P: S.sphere(P, (0.19 * fx, 0.19 * fy, zs + 0.25), 0.04), "led")
    # rotating rivets on the saucer top
    for k in range(12):
        a = ang + k * math.pi / 6 + math.pi / 12
        c = (0.46 * math.sin(a), -0.46 * math.cos(a), zs + 0.2)
        sc.add(lambda P, c=c: S.sphere(P, c, 0.022), "metal")
    # emitter arm on top of the saucer, pointing at `ang`
    za = zs + 0.28
    sc.add(lambda P: S.box(P, (fx * arm * 0.5, fy * arm * 0.5, za), (arm * 0.5 + 0.05, 0.11, 0.07), ang, 0.025), "hull")
    for side in (-1, 1):                                                                       # heat-sink fins
        vx, vy = math.cos(ang) * 0.14 * side, math.sin(ang) * 0.14 * side
        sc.add(lambda P, vx=vx, vy=vy: S.box(P, (fx * arm * 0.45 + vx, fy * arm * 0.45 + vy, za - 0.01),
                                              (arm * 0.3, 0.025, 0.045), ang, 0.008), "metal")
    sc.add(lambda P: S.hcyl(P, (0, 0, za), ang, 0.085, arm - 0.02, arm + 0.14, 0.015), "copper")
    sc.add(lambda P: S.hcyl(P, (0, 0, za), ang, 0.06, arm + 0.12, arm + 0.165, 0.01), "lens")
    return arm + 0.17, za


# ----------------------------------------------------------------------------- surface detail
def make_shade(ang):
    def shade(name, P, N, c):
        x, y, z = P[:, 0], P[:, 1], P[:, 2]
        r = np.sqrt(x * x + y * y)
        theta = np.arctan2(x, -y) - ang
        grime = S.fbm(P, 6.0, 3)
        fine = S.vnoise(P, 40.0)
        mult = 0.74 + 0.4 * grime + 0.12 * fine
        top = N[:, 2] > 0.85
        if name in ("hull", "hull_dk"):
            # panel lines: radial on round tops (rotating with the head), grid on the platform
            lines = np.zeros(len(P), bool)
            if name == "hull":
                ring = np.abs(r - 0.36) < 0.006
                sector = np.abs(((theta * 6 / math.pi) % 2) - 1) > 0.985
                plat = (z < BASE_TOP + 0.01) & top
                grid = plat & ((np.abs((x * 2.5) % 1 - 0.5) > 0.485) | (np.abs((y * 2.5) % 1 - 0.5) > 0.485)) & (r > 0.62)
                lines = (top & (z > BASE_TOP + 0.05) & (ring | (sector & (r > 0.12)))) | grid
                side = (N[:, 2] < 0.3) & (z < BASE_TOP)
                lines |= side & (np.abs(((z - 0.06) / (BASE_TOP - 0.06) * 3) % 1 - 0.5) > 0.47)
            mult = mult * np.where(lines, 0.42, 1.0)
            # worn edges: brighten where the surface turns (low |N.z| near tops)
            edge = (np.abs(N[:, 2]) > 0.25) & (np.abs(N[:, 2]) < 0.75)
            mult = mult * np.where(edge & (fine > 0.55), 1.15, 1.0)
        elif name == "metal":
            mult = mult * (0.9 + 0.2 * S.vnoise(P, 30.0, (1, 1, 8)))
        elif name == "copper":
            mult = mult * (0.85 + 0.3 * S.vnoise(P, 25.0, (6, 6, 1)))
        elif name == "rubber":
            mult = mult * (0.85 + 0.15 * fine)
        elif name == "strip":
            # ship-style phaser array: 8 lit segments with dark separators, brightest towards the emitter
            seg = np.abs(((theta * 8 / (2 * math.pi)) % 1) - 0.5) < 0.42
            facing = 0.55 + 0.45 * np.cos(theta)
            return c * np.where(seg, 1.0, 0.5)[:, None], np.where(seg, facing, 0.0)
        return c * mult[:, None]
    return shade


# ----------------------------------------------------------------------------- rendering helpers
def scene_head(ang, s):
    sc = S.Scene(MATS)
    reach, za = add_head(sc, ang, s)
    return sc, reach, za


def scene_base(broken=False):
    sc = S.Scene(MATS)
    add_base(sc, broken)
    return sc


def frame_shadow(sc):
    img = S.render_shadow(sc, SW, FH, ORIGIN, ss=SS)
    return img


def sheet(frames, line_length, fw, fh):
    rows = math.ceil(len(frames) / line_length)
    out = Image.new("RGBA", (fw * line_length, fh * rows), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        out.paste(f, ((i % line_length) * fw, (i // line_length) * fh))
    return out


def shifts(w, h):
    """Sprite shift (tiles) so that pixel ORIGIN lands on the entity centre."""
    return ((w / 2 - ORIGIN[0]) / 64, (h / 2 - ORIGIN[1]) / 64)


def main():
    os.makedirs(OUT, exist_ok=True)
    n_dirs = 8 if QUICK else 64
    # ---- base, base shadow, remnants
    base = scene_base()
    img, _ = S.render(base, FW, FH, ORIGIN, ss=SS, shade_fn=make_shade(0))
    img.save(os.path.join(OUT, "base.png"))
    frame_shadow(base).save(os.path.join(OUT, "base-shadow.png"))
    rem = scene_base(broken=True)
    for k, (dx, dy, a) in enumerate([(0.55, 0.2, 0.7), (-0.3, -0.55, 2.1), (0.2, 0.6, 4.0)]):   # debris
        rem.add(lambda P, dx=dx, dy=dy, a=a: S.box(P, (dx, dy, BASE_TOP + 0.03), (0.12, 0.05, 0.03), a, 0.01), "hull_dk")
    rem.add(lambda P: S.cyl(P, (-0.15, 0.1), 0.2, BASE_TOP, BASE_TOP + 0.12, 0.03), "metal")        # stump
    r_img, _ = S.render(rem, FW, FH, ORIGIN, ss=SS, shade_fn=make_shade(0))
    arr = np.asarray(r_img, np.float32); arr[..., :3] *= 0.55                                   # burnt
    Image.fromarray(arr.astype(np.uint8), "RGBA").save(os.path.join(OUT, "remnants.png"))
    print("base done")

    # ---- head: 64 directions (prepared + glow + shadow)
    heads, glows, shadows = [], [], []
    reach = za = None
    for i in range(n_dirs):
        ang = 2 * math.pi * i / n_dirs
        sc, reach, za = scene_head(ang, 1.0)
        img, glow = S.render(sc, FW, FH, ORIGIN, ss=SS, shade_fn=make_shade(ang), glow_scale=0.75)
        heads.append(img); glows.append(glow); shadows.append(frame_shadow(sc))
        print(f"head {i + 1}/{n_dirs}", end="\r", flush=True)
    print()
    ll = 8
    sheet(heads, ll, FW, FH).save(os.path.join(OUT, "head.png"))
    sheet(glows, ll, FW, FH).save(os.path.join(OUT, "head-glow.png"))
    sheet(shadows, ll, SW, FH).save(os.path.join(OUT, "head-shadow.png"))

    # ---- raising: 4 directions x 8 frames, folded: 4 directions
    raise_f, raise_s, fold_f, fold_s = [], [], [], []
    for d in range(4):
        ang = d * math.pi / 2
        for f in range(8):
            s = f / 7
            sc, _, _ = scene_head(ang, s)
            img, _ = S.render(sc, FW, FH, ORIGIN, ss=SS, shade_fn=make_shade(ang))
            raise_f.append(img); raise_s.append(frame_shadow(sc))
            if f == 0:
                fold_f.append(img); fold_s.append(raise_s[-1])
        print(f"raise dir {d + 1}/4", end="\r", flush=True)
    print()
    sheet(raise_f, 8, FW, FH).save(os.path.join(OUT, "raising.png"))
    sheet(raise_s, 8, SW, FH).save(os.path.join(OUT, "raising-shadow.png"))
    sheet(fold_f, 4, FW, FH).save(os.path.join(OUT, "folded.png"))
    sheet(fold_s, 4, SW, FH).save(os.path.join(OUT, "folded-shadow.png"))

    # ---- config for Lua: beam origin and sprite shifts
    sx, sy = shifts(FW, FH)
    ssx, ssy = shifts(SW, FH)
    with open(os.path.join(ROOT, "config", "tower_emitter.lua"), "w") as fh:
        fh.write("-- generated by tools/gen_tower.py, do not edit by hand\n")
        fh.write("return {\n")
        fh.write(f"  ground_offset = {reach:.4f}, -- emitter tip distance from centre (tiles, rotated with the head)\n")
        fh.write(f"  height = {S.A * za:.4f},        -- emitter tip height on screen (tiles)\n")
        fh.write(f"  shift = {{ {sx:.4f}, {sy:.4f} }},\n")
        fh.write(f"  shadow_shift = {{ {ssx:.4f}, {ssy:.4f} }},\n")
        fh.write("}\n")
    print("tower sprites written to", OUT)

    if "--preview" in sys.argv:
        preview(heads, glows, shadows, img_base=Image.open(os.path.join(OUT, "base.png")),
                base_sh=Image.open(os.path.join(OUT, "base-shadow.png")))


def render_icon(size):
    """Whole tower (base + raised head pointing north-east, glow on) as a Factorio-style icon."""
    from PIL import ImageFilter
    old_px = S.PX
    S.PX = 150 if size > 64 else 120
    sc = S.Scene(MATS)
    add_base(sc)
    add_head(sc, math.pi / 4, 1.0)
    W = H = 400
    img, glow = S.render(sc, W, H, (200, 250), ss=2, shade_fn=make_shade(math.pi / 4), glow_scale=0.8)
    S.PX = old_px
    a = np.asarray(img, np.float32)
    g = np.asarray(glow, np.float32)
    tint = np.array([1.0, 0.55, 0.25])
    rgb = a[..., :3] + g[..., :3] * tint
    alpha = np.maximum(a[..., 3], g[..., 3] * 0.8)
    img = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), alpha]).astype(np.uint8), "RGBA")
    # dark outline like vanilla icons
    al = img.split()[3]
    ol = al.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(1))
    base = Image.new("RGBA", img.size, (24, 22, 22, 0)); base.putalpha(ol)
    base.alpha_composite(img)
    img = base.crop(base.getbbox())
    box = size - 2
    k = box / max(img.size)
    w, h = round(img.size[0] * k), round(img.size[1] * k)
    small = img.resize((w, h), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=0.6, percent=50, threshold=1))
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.alpha_composite(small, ((size - w) // 2, (size - h) // 2))
    return out


def preview(heads, glows, shadows, img_base, base_sh):
    """In-game-like composite: dirt ground, shadows, base, head, glow; several directions; zoom x2 and x1."""
    n = len(heads)
    picks = [0, n // 8, n // 4, 3 * n // 8, n // 2, 5 * n // 8, 3 * n // 4, 7 * n // 8]
    tiles = []
    for i in picks:
        g = Image.new("RGBA", (SW, FH), (92, 78, 58, 255))
        noise = (np.random.default_rng(i).random((FH, SW)) * 18).astype(np.uint8)
        arr = np.asarray(g).copy(); arr[..., :3] = np.clip(arr[..., :3].astype(int) + noise[..., None] - 9, 0, 255)
        g = Image.fromarray(arr.astype(np.uint8))
        shadow_layer = Image.new("RGBA", (SW, FH), (0, 0, 0, 0))
        for sh in (base_sh, shadows[i]):
            a = np.asarray(sh)[..., 3]
            shadow_layer = Image.fromarray(np.maximum(np.asarray(shadow_layer), np.dstack([np.zeros_like(a)] * 3 + [a])))
        sa = np.asarray(shadow_layer).astype(np.float32); sa[..., 3] *= 0.55
        g.alpha_composite(Image.fromarray(sa.astype(np.uint8)))
        g.alpha_composite(img_base, (0, 0))
        g.alpha_composite(heads[i], (0, 0))
        ga = np.asarray(g).astype(np.float32)
        gl = np.asarray(glows[i]).astype(np.float32)
        ga[:, :FW, :3] = np.clip(ga[:, :FW, :3] + gl[..., :3] * np.array([1.0, 0.55, 0.25]), 0, 255)  # voyager tint
        tiles.append(Image.fromarray(ga.astype(np.uint8)))
    big = Image.new("RGBA", (SW * 4, FH * 2 + FH // 2 + 10), (30, 30, 30, 255))
    for k, t in enumerate(tiles):
        big.alpha_composite(t, ((k % 4) * SW, (k // 4) * FH))
    for k, t in enumerate(tiles[:4]):   # 1:1 in-game size (scale 0.5 => half the HR pixels)
        big.alpha_composite(t.resize((SW // 2, FH // 2), Image.LANCZOS), (k * SW // 2 + 10, FH * 2 + 5))
    os.makedirs(os.path.join(ROOT, "dist"), exist_ok=True)
    big.save(os.path.join(ROOT, "dist", "tower_preview.png"))
    print("preview:", os.path.join(ROOT, "dist", "tower_preview.png"))


if __name__ == "__main__":
    if "--icon" in sys.argv:
        icon_dir = os.path.join(ROOT, "graphics", "icons")
        render_icon(64).save(os.path.join(icon_dir, "tower.png"))
        render_icon(256).save(os.path.join(ROOT, "dist", "tower_icon_256.png"))
        print("tower icons written")
    else:
        main()
