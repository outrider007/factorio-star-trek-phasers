#!/usr/bin/env python3
"""Mod portal gallery: 1920x1080 promotional renders built only from the mod's own models and sprites.

Weapons are re-rendered from tools/gen_icons.py and the tower from tools/gen_tower.py at high resolution.
Run:  python3 tools/gen_gallery.py [name ...]      -> portal/gallery/<name>.png (all pictures in parallel)
The portal crops its previews to the central square, so all text and weapons stay inside SAFE (x range);
`--preview` also writes dist/gallery_preview.png with the cropped previews.
Font: Titillium Web (OFL) from ~/.local/share/fonts/titillium, otherwise DejaVu Sans.
"""
import math
import os
import re
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_icons as gi  # noqa: E402

ROOT = gi.ROOT
OUT = os.path.join(ROOT, "portal", "gallery")
FX = os.path.join(ROOT, "graphics", "entity", "fx")
W, H = 1920, 1080
SAFE = (W - H) // 2 + 20, (W + H) // 2 - 20      # visible in the square preview, with a small margin
ORANGE = np.array([1.0, 0.45, 0.2])          # Voyager beam colour, same as config/visuals.lua
TEXT, MUTED, ACCENT = (240, 236, 228), (178, 172, 162), (255, 150, 80)


def setting(name):
    """Default value from settings.lua, so the numbers in the pictures match the mod."""
    src = open(os.path.join(ROOT, "settings.lua")).read()
    return float(re.search(r'num\("%s", ([\d.]+)' % re.escape(name), src).group(1))


def font(size, weight="Bold"):
    p = os.path.expanduser(f"~/.local/share/fonts/titillium/TitilliumWeb-{weight}.ttf")
    if not os.path.exists(p):
        p = "/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("" if weight == "Regular" else "-Bold")
    return ImageFont.truetype(p, size)


# ----------------------------------------------------------------------------- weapons at high resolution
MUZZLE = {"type1": (70, 21), "type2": (94, 18), "type3": (119, 27), "torpedo-launcher": (115, 28),
          "torpedo": (90, 25), "grenade": (70, 29), "cell": (21, 5)}      # design units


def weapon(name, angle, scale):
    """Render a weapon at `scale` px per design unit. Returns (RGBA image, muzzle position in it).
    It is drawn at least twice as large and scaled down, which smooths the edges."""
    want, scale = scale, math.ceil(scale * 2)
    gi.SS, gi.ANG, gi.fit = scale, angle, lambda im, margin=1: im
    size = {}

    class Soft(gi.Canvas):                    # fade the bloom out before the canvas edge
        def finish(self, angle=0, outline=0.8, grime=True):
            size["wh"] = (self.W, self.H)
            yy, xx = np.mgrid[0:self.H, 0:self.W]
            d = np.minimum(np.minimum(xx, self.W - 1 - xx), np.minimum(yy, self.H - 1 - yy))
            self.glow *= np.clip(d / (4.0 * scale), 0, 1)[..., None] ** 2
            return super().finish(angle, outline, grime)

    old, gi.Canvas = gi.Canvas, Soft
    try:
        img = gi.ICONS[name]()
    finally:
        gi.Canvas = old
    w, h = size["wh"]
    a = math.radians(angle if name != "cell" else 0)
    mx, my = MUZZLE[name][0] * scale - w / 2, MUZZLE[name][1] * scale - h / 2
    pos = (mx * math.cos(a) + my * math.sin(a) + img.width / 2, -mx * math.sin(a) + my * math.cos(a) + img.height / 2)
    k = want / scale
    return img.resize((round(img.width * k), round(img.height * k)), Image.LANCZOS), (pos[0] * k, pos[1] * k)


# ----------------------------------------------------------------------------- backgrounds and light
def cloud(seed, cells, w=W, h=H, octaves=5):
    rng = np.random.default_rng(seed)
    out, amp, tot = np.zeros((h, w)), 1.0, 0
    for o in range(octaves):
        n = cells * 2 ** o
        im = Image.fromarray(rng.random((max(2, n * h // w) + 2, n + 2)).astype("float32"), "F")
        out += np.asarray(im.resize((w, h), Image.BICUBIC)) * amp
        tot += amp
        amp *= 0.55
    return out / tot


def space(seed=1, warm=(0.62, 0.35)):
    """Dark sky with a faint warm/blue nebula and stars. Float array 0..255."""
    yy, xx = np.mgrid[0:H, 0:W]
    base = np.array([13, 16, 24.0]) * np.ones((H, W, 3))
    def wisps(sd, cells):                      # soft threshold (no flat patches), broken up by finer noise
        big, fine = cloud(sd, cells, octaves=6), cloud(sd + 7, cells * 5)
        return 1 / (1 + np.exp(-(big - 0.56) * 17)) * (0.35 + 1.3 * np.clip(fine - 0.2, 0, 1))
    n1, n2 = wisps(seed, 4), wisps(seed + 50, 5)
    dx, dy = xx / W - warm[0], (yy / H - warm[1]) * H / W
    spot = np.exp(-(dx * dx + dy * dy) / 0.09)
    base += (n1 * (0.25 + spot))[..., None] * np.array([92, 44, 24]) + n2[..., None] * np.array([12, 26, 46])
    rng = np.random.default_rng(seed + 9)
    stars = np.zeros((H, W))
    for r, cnt, amp in ((0, 900, 130), (0.8, 170, 700), (1.6, 32, 2600)):
        layer = np.zeros((H, W), "uint8")
        layer[rng.integers(0, H, cnt), rng.integers(0, W, cnt)] = rng.uniform(75, 255, cnt)
        if r:
            layer = np.asarray(Image.fromarray(layer).filter(ImageFilter.GaussianBlur(r)))
        stars += layer / 255.0 * amp
    base += stars[..., None] * np.array([1, 0.96, 0.9])
    return vignette(base)


def vignette(a, k=0.5):
    yy, xx = np.mgrid[0:H, 0:W]
    r = ((xx / W - 0.5) ** 2 + (yy / H - 0.5) ** 2) * 2
    return a * (1 - k * r)[..., None]


def screen(a, light):
    """Add light without hard clipping."""
    return 255 - (255 - np.clip(a, 0, 255)) * (1 - np.clip(light, 0, 255) / 255)


def beam(a, p0, p1, width, whiten=0.0, seed=3, strength=1.0, fade_in=0):
    """Phaser beam between two points: hot core, coloured body, wide glow, slight flicker along its length."""
    yy, xx = np.mgrid[0:H, 0:W].astype("float32")
    d = np.array(p1, float) - p0
    L = np.hypot(*d)
    u = d / L
    along = (xx - p0[0]) * u[0] + (yy - p0[1]) * u[1]
    side = np.abs((xx - p0[0]) * -u[1] + (yy - p0[1]) * u[0])
    over = np.maximum(np.maximum(-along, along - L), 0)
    dist = np.hypot(side, over)
    rng = np.random.default_rng(seed)
    flick = np.interp(along, np.linspace(0, L, max(8, int(L / 14))), rng.uniform(0.86, 1.12, max(8, int(L / 14))))
    tint = ORANGE * (1 - whiten) + whiten
    core = np.exp(-(dist / (width * 0.30)) ** 2)
    body = np.exp(-(dist / (width * 0.85 * flick)) ** 2)
    halo = np.exp(-dist / (width * 2.6))
    light = (body * 235 + halo * 95)[..., None] * tint + core[..., None] * np.array([255, 226, 190]) * 0.9
    if fade_in:                                # tail that starts from nothing
        light = light * (np.clip(along / fade_in, 0, 1) ** 1.5)[..., None]
    return screen(a, light * strength)


def flare(a, p, r, whiten=0.0, n=9, seed=5):
    yy, xx = np.mgrid[0:H, 0:W].astype("float32")
    dx, dy = xx - p[0], yy - p[1]
    d = np.hypot(dx, dy) / r
    th = np.arctan2(dy, dx)
    rng = np.random.default_rng(seed)
    rays = np.zeros_like(d)
    for k in range(n):
        dth = np.angle(np.exp(1j * (th - (2 * math.pi * k / n + rng.uniform(-0.25, 0.25)))))
        rays += np.exp(-(dth * 14) ** 2) * np.exp(-d * rng.uniform(1.6, 3.2))
    tint = ORANGE * (1 - whiten) + whiten
    light = (np.exp(-d * 2.2) * 210 + rays * 190)[..., None] * tint
    light = light + np.exp(-(d * 4.5) ** 2)[..., None] * np.array([255, 235, 210])
    return screen(a, light)


def paste(a, img, xy, shadow=0):
    if shadow:
        al = Image.new("L", (W, H), 0)
        al.paste(img.split()[3], (int(xy[0] + shadow * 0.5), int(xy[1] + shadow)))
        s = np.asarray(al.filter(ImageFilter.GaussianBlur(shadow)), float) / 255 * 0.6
        a = a * (1 - s[..., None])
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    layer.paste(img, (int(xy[0]), int(xy[1])))
    f = np.asarray(layer, float)
    al = f[..., 3:] / 255
    return a * (1 - al) + f[..., :3] * al


def paste_at(a, img, anchor, target, shadow=0):
    """Paste so that `anchor` (a point inside img) lands on `target`."""
    return paste(a, img, (round(target[0] - anchor[0]), round(target[1] - anchor[1])), shadow)


def sprite(name, frame, fw, fh, per_line):
    s = Image.open(os.path.join(FX, name + ".png")).convert("RGBA")
    x, y = frame % per_line * fw, frame // per_line * fh
    return s.crop((x, y, x + fw, y + fh))


def add_sprite(a, spr, centre, size, tint=(1, 1, 1), gain=1.0):
    """Additive sprite from the game, scaled up; `centre` is the middle of the frame."""
    k = size / spr.width
    s = spr.resize((round(size), round(spr.height * k)), Image.BICUBIC).filter(ImageFilter.GaussianBlur(k * 0.45))
    yy, xx = np.mgrid[0:s.height, 0:s.width]    # fade towards the frame border so that no square edge shows
    edge = np.minimum(np.minimum(xx, s.width - 1 - xx), np.minimum(yy, s.height - 1 - yy)) / (s.width * 0.16)
    s.putalpha(Image.fromarray((np.asarray(s.split()[3]) * np.clip(edge, 0, 1)).astype("uint8")))
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    layer.paste(s, (round(centre[0] - s.width / 2), round(centre[1] - s.height / 2)))
    f = np.asarray(layer, float)
    return screen(a, f[..., :3] * f[..., 3:] / 255 * np.array(tint) * gain)


# ----------------------------------------------------------------------------- text
def finish(a, name, draw_text):
    img = Image.fromarray(np.clip(a, 0, 255).astype("uint8"), "RGB")
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_text(ImageDraw.Draw(layer))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh.putalpha(layer.split()[3].filter(ImageFilter.GaussianBlur(8)).point(lambda v: min(255, int(v * 1.3))))
    img = img.convert("RGBA")
    img.alpha_composite(sh)
    img.alpha_composite(layer)
    os.makedirs(OUT, exist_ok=True)
    img.convert("RGB").save(os.path.join(OUT, name + ".png"), optimize=True)
    return name


def label(d, xy, txt, size, weight="Bold", fill=TEXT, anchor="ma"):
    f = font(size, weight)
    x0, _, x1, _ = d.textbbox(xy, txt, font=f, anchor=anchor)
    assert SAFE[0] <= x0 and x1 <= SAFE[1], f"text leaves the square preview: {txt!r} {x0}..{x1}"
    d.text(xy, txt, font=f, fill=fill, anchor=anchor)


def heading(d, title, sub):
    label(d, (W // 2, 40), title, 100)
    label(d, (W // 2, 172), sub, 36, "Regular", MUTED)


# ----------------------------------------------------------------------------- pictures
def hero():
    a = space(4, warm=(0.68, 0.32))
    img, m = weapon("type3", 14, 7.7)
    t = (1370, 330)
    end = (W + 200, t[1] - (W + 200 - t[0]) * math.tan(math.radians(14)))
    a = paste_at(a, img, m, t, 26)
    a = flare(beam(a, t, end, 17), t, 170)

    def text(d):
        label(d, (W // 2, 770), "Star Trek Phasers", 132)
        label(d, (W // 2, 940), "Hand phasers, photon torpedoes and", 40, "Regular", MUTED)
        label(d, (W // 2, 988), "a phaser tower for Factorio 2.0", 40, "Regular", MUTED)
    return finish(a, "01_star_trek_phasers", text)


def phasers():
    a = space(11, warm=(0.5, 0.45))
    rows = [(375, "type1", 4.6, "Type-1", "Hand phaser", "Stun, heat"),
            (635, "type2", 3.7, "Type-2", "Phaser pistol", "Stun, heat, disintegrate"),
            (905, "type3", 3.9, "Type-3", "Compression rifle", "Stun, heat, disintegrate")]
    for y, key, sc, *_ in rows:
        img, _ = weapon(key, 0, sc)
        box = img.split()[3].point(lambda v: 255 if v > 200 else 0).getbbox()
        a = paste_at(a, img, ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2), (700, y), 18)

    def text(d):
        heading(d, "Three hand phasers", "Press Alt+V to switch the mode")
        for y, key, _, title, sub, modes_ in rows:
            label(d, (1000, y - 96), title, 64, anchor="la")
            label(d, (1002, y - 18), sub, 36, "SemiBold", ACCENT, "la")
            label(d, (1002, y + 30), modes_, 30, "Regular", MUTED, "la")
            label(d, (1002, y + 68), "Damage %g, range %g" % (setting(key + "-damage"), setting(key + "-range")),
                  30, "Regular", MUTED, "la")
    return finish(a, "02_hand_phasers", text)


def modes():
    a = space(23, warm=(0.75, 0.5))
    rows = [(330, "Stun", ["Light damage, slows the target"], 9, 0.55), (590, "Heat", ["Full damage"], 13, 0.0),
            (850, "Disintegrate", ["Heavy damage with splash,", "vaporises the target"], 19, 0.15)]
    img, m = weapon("type2", 0, 3.2)
    hit_x = 1385
    for y, title, _, width, whiten in rows:
        t = (752, y)
        a = paste_at(a, img, m, t, 14)
        tint = ORANGE * (1 - whiten) + whiten
        a = flare(beam(a, t, (hit_x, y), width, whiten, seed=y), t, 70 + width * 3, whiten)
        if title == "Disintegrate":
            a = add_sprite(a, sprite("disintegrate", 8, 128, 160, 8), (hit_x + 5, y - 38), 280, tint, 1.2)
            a = flare(a, (hit_x, y), 130, whiten)
        else:
            a = add_sprite(a, sprite("impact", 4 if title == "Heat" else 3, 128, 128, 6), (hit_x, y),
                           250 if title == "Heat" else 190, tint, 1.0)
        if title == "Stun":
            a = add_sprite(a, sprite("stun", 2, 64, 64, 8), (hit_x, y), 190, (0.6, 0.8, 1), 0.8)

    def text(d):
        heading(d, "Set phasers to stun", "Or not. Press Alt+V to switch the mode")
        for y, title, sub, *_ in rows:
            label(d, (815, y + 22), title, 56, anchor="la")
            for k, line in enumerate(sub):
                label(d, (817, y + 96 + k * 36), line, 30, "Regular", MUTED, "la")
    return finish(a, "03_modes", text)


def torpedoes():
    a = space(31, warm=(0.7, 0.45))
    ang = 28
    slope = math.tan(math.radians(ang))
    img, m = weapon("torpedo-launcher", ang, 4.5)
    t = (905, 715)
    boom = (1305, t[1] - (1305 - t[0]) * slope)
    a = add_sprite(a, sprite("photon-explosion", 5, 256, 256, 8), boom, 560, (1, 1, 1), 1.05)
    a = flare(a, boom, 200)
    a = paste_at(a, img, m, t, 22)
    a = flare(a, t, 90)
    k = 0.36
    tp = (t[0] + (boom[0] - t[0]) * k, t[1] + (boom[1] - t[1]) * k)
    a = beam(a, (tp[0] - 120, tp[1] + 120 * slope), tp, 7, 0, strength=0.7, fade_in=130)
    a = add_sprite(a, sprite("torpedo", 4, 64, 64, 8), tp, 170, (1, 1, 1), 1.0)
    a = flare(a, tp, 80, 0.2)
    return finish(a, "04_photon_torpedoes", lambda d: heading(
        d, "Photon torpedoes", "%g damage in a radius of %g tiles" % (setting("torpedo-damage"),
                                                                    setting("torpedo-splash-radius"))))


def tower_tile(args):
    """One tile of the high-resolution tower render (tiles overlap by PAD px because of the bloom)."""
    import gen_tower as gt
    px, ang, x, y, w, h, o, shadow = args
    S, S.PX = gt.S, px
    sc = S.Scene(gt.MATS)
    gt.add_base(sc)
    gt.add_head(sc, ang, 1.0)
    origin = (o[0] - x, o[1] - y)
    if shadow:
        return x, y, (S.render_shadow(sc, w, h, origin, ss=1),)
    return x, y, S.render(sc, w, h, origin, ss=2, shade_fn=gt.make_shade(ang), glow_scale=0.8)


def tower_scene(px, ang):
    """High-resolution tower: (image, glow, shadow, ground centre, emitter tip). Rendered as parallel tiles."""
    import gen_tower as gt
    w, h, pad, step = int(px * 3.6), int(px * 2.7), 20, 150
    o = (int(px * 1.3), int(h * 0.62))
    reach, za = gt.add_head(gt.S.Scene(gt.MATS), ang, 1.0)
    tip = (o[0] + math.sin(ang) * reach * px, o[1] + (-math.cos(ang) * reach - gt.S.A * za) * px)
    cache = [os.path.join(ROOT, "dist", f"gallery_tower_{px}_{round(math.degrees(ang))}_{k}.png") for k in range(3)]
    if all(map(os.path.exists, cache)):        # delete these files after changing the tower model
        return (*[Image.open(c).convert("RGBA") for c in cache], o, tip)
    jobs = [(px, ang, x - pad, y - pad, step + 2 * pad, step + 2 * pad, o, sh)
            for sh in (False, True) for y in range(0, h, step) for x in range(0, w if sh else int(px * 2.6), step)]
    layers = [Image.new("RGBA", (w, h), (0, 0, 0, 0)) for _ in range(3)]
    with ProcessPoolExecutor(max_workers=6) as ex:
        for x, y, imgs in ex.map(tower_tile, jobs):
            for im, layer in zip(imgs, layers[:2] if len(imgs) == 2 else layers[2:]):
                layer.paste(im.crop((pad, pad, pad + step, pad + step)), (x + pad, y + pad))
    for c, layer in zip(cache, layers):
        layer.save(c)
    return (*layers, o, tip)


def tower():
    # dusty ground, lit from the top left
    n, f = cloud(5, 7), cloud(6, 90, octaves=3)
    g = np.array([104, 84, 58.0]) * (0.62 + 0.55 * n + 0.34 * (f - 0.5))[..., None]
    grit = np.random.default_rng(2).normal(0, 4.5, (H, W, 1))
    a = vignette(g * 0.62 + grit, 0.75)
    img, glow, shadow, o, tip = tower_scene(300, math.radians(68))
    pos = (850, 765)
    off = (pos[0] - o[0], pos[1] - o[1])
    sh = np.asarray(shadow).copy()
    sh[..., 3] = (sh[..., 3] * 0.6).astype("uint8")
    a = paste(a, Image.fromarray(sh, "RGBA").filter(ImageFilter.GaussianBlur(3)), off)
    a = paste(a, img, off)
    gl = Image.new("RGB", (W, H))
    gl.paste(glow.convert("RGB"), off)
    a = screen(a, np.asarray(gl, float) * ORANGE)
    a = screen(a, np.asarray(gl.filter(ImageFilter.GaussianBlur(26)), float) * ORANGE * 1.4)
    t = (tip[0] + off[0], tip[1] + off[1])
    d = math.radians(68)
    end = (W + 200, t[1] - (W + 200 - t[0]) / math.tan(d))
    # the beam lights up the ground below it
    yy, xx = np.mgrid[0:H, 0:W]
    below = np.abs(yy - (t[1] - (xx - t[0]) / math.tan(d) + 300 * 0.45))
    lit = np.exp(-(below / 150) ** 2) * np.clip((xx - t[0]) / 200, 0, 1)
    a = a * (1 + lit[..., None] * ORANGE * 0.9)
    a = flare(beam(a, t, end, 19), t, 190)
    return finish(a, "05_phaser_tower", lambda dr: heading(
        dr, "Phaser tower", "Runs on electricity, no ammo needed. %g damage, range %g" % (
            setting("tower-damage"), setting("tower-range"))))


def ammo():
    a = space(47, warm=(0.62, 0.52))
    cell, _ = weapon("cell", 0, 7.4)
    a = paste_at(a, cell, (cell.width / 2, cell.height / 2), (645, 555), 24)
    gren, _ = weapon("grenade", 24, 6)
    a = add_sprite(a, sprite("overload-explosion", 10, 192, 192, 8), (1210, 555), 640, (1, 1, 1), 1.6)
    a = paste_at(a, gren, (gren.width / 2, gren.height / 2), (1210, 555), 0)

    def text(d):
        heading(d, "Cells and grenades", "No cells left? Phasers also run on the batteries in your armor")
        for x, title, sub in ((645, "Phaser cell", ["%g shots" % setting("cell-shots")]),
                              (1210, "Overload grenade", ["%g damage in a radius" % setting("grenade-damage"),
                                                          "of %g tiles" % setting("grenade-radius")])):
            label(d, (x, 850), title, 58)
            for k, line in enumerate(sub):
                label(d, (x, 930 + k * 40), line, 34, "Regular", MUTED)
    return finish(a, "06_cell_and_grenade", text)


PICTURES = {"hero": hero, "phasers": phasers, "modes": modes, "torpedoes": torpedoes, "tower": tower, "ammo": ammo}


def run(name):
    return PICTURES[name]()


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=4) as ex:
        for done in ex.map(run, [x for x in sys.argv[1:] if x in PICTURES] or list(PICTURES)):
            print("written", done)
    if "--preview" in sys.argv:                # how the portal shows them: central square, about 145 px
        names = sorted(n for n in os.listdir(OUT) if n.endswith(".png"))
        sheet = Image.new("RGB", (len(names) * 300, 300 + 155), (64, 64, 64))
        for i, n in enumerate(names):
            sq = Image.open(os.path.join(OUT, n)).crop(((W - H) // 2, 0, (W + H) // 2, H))
            sheet.paste(sq.resize((295, 295), Image.LANCZOS), (i * 300, 0))
            sheet.paste(sq.resize((145, 145), Image.LANCZOS), (i * 300, 305))
        sheet.save(os.path.join(ROOT, "dist", "gallery_preview.png"))
