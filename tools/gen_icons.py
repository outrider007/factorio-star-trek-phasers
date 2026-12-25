#!/usr/bin/env python3
"""Procedural icon renderer in a Factorio-like style (original, Star Trek-inspired designs).

Style rules taken from vanilla icons: light from the top-left, volumetric metal shading, contact shadows
between parts, material textures (brushed metal, knurled rubber, chipped paint), small mechanical details,
gritty dirt, soft dark outline, weapons drawn diagonally pointing up-right.

Run:  python3 tools/gen_icons.py            -> graphics/icons/*.png (64x64)
      python3 tools/gen_icons.py --preview  -> also writes dist/icon_preview.png (3x zoom + 1:1)
Change colours in PALETTE or shapes in the draw_* functions, or just replace the PNG files.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "graphics", "icons")
SIZE = 64
SS = 8  # supersampling: 1 design unit = SS pixels

PALETTE = {
    "gunmetal": (104, 104, 106),
    "dark": (66, 65, 66),
    "rubber": (52, 50, 50),
    "steel": (150, 149, 145),
    "panel": (128, 127, 122),
    "copper": (190, 124, 62),
    "orange": (255, 140, 40),
    "amber": (255, 176, 60),
    "red": (255, 80, 40),
    "hot": (255, 205, 130),
    "cable": (40, 38, 38),
    "outline": (24, 22, 22),
}
P = PALETTE


def _noise(rng, h, w, blur):
    img = Image.fromarray((rng.random((h, w)) * 255).astype("uint8"))
    if blur > 0:
        img = img.filter(ImageFilter.GaussianBlur(blur))
    a = np.asarray(img, float) / 255 - 0.5
    return a / (a.std() + 1e-6) * 0.15   # std 0.15 -> values roughly within +-0.45


class Canvas:
    """Float RGBA canvas in design units (w x h units)."""

    def __init__(self, w, h, seed=1):
        self.W, self.H = w * SS, h * SS
        self.rgb = np.zeros((self.H, self.W, 3))
        self.a = np.zeros((self.H, self.W))
        self.glow = np.zeros((self.H, self.W, 3))
        self.rng = np.random.default_rng(seed)
        H, W = self.H, self.W
        # texture fields
        self.fine = _noise(self.rng, H, W, SS * 0.9)
        self.coarse = _noise(self.rng, H, W, SS * 2.5)
        self.blotch = _noise(self.rng, H, W, SS * 1.4)
        streak = Image.fromarray((self.rng.random((H, max(4, W // 40))) * 255).astype("uint8"))
        self.brush_h = np.asarray(streak.resize((W, H), Image.BILINEAR), float) / 255 - 0.5
        streak = Image.fromarray((self.rng.random((max(4, H // 40), W)) * 255).astype("uint8"))
        self.brush_v = np.asarray(streak.resize((W, H), Image.BILINEAR), float) / 255 - 0.5
        yy, xx = np.mgrid[0:H, 0:W]
        p = SS * 1.1
        self.knurl = (((xx + yy) % p) < p * 0.45) ^ (((xx - yy) % p) < p * 0.45)

    # ----- masks
    def _mask(self, kind, pts, r=0):
        m = Image.new("L", (self.W, self.H), 0)
        d = ImageDraw.Draw(m)
        s = [(x * SS, y * SS) for x, y in pts]
        if kind == "poly":
            d.polygon(s, fill=255)
        elif kind == "rect":
            d.rounded_rectangle([s[0], s[1]], radius=r * SS, fill=255)
        elif kind == "ellipse":
            d.ellipse([s[0], s[1]], fill=255)
        return m

    def _contact_shadow(self, m, ma, strength=0.55):
        """Darken what is already drawn just below/right of the new part (light from top-left)."""
        off = int(SS * 0.9)
        sh = np.zeros_like(ma)
        sh[off:, off:] = ma[:-off, :-off]
        sh = np.asarray(Image.fromarray((sh * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(SS * 0.9)), float) / 255
        k = 1 - strength * sh * (1 - ma)
        self.rgb *= k[..., None]

    # ----- a shaded solid part
    def part(self, kind, pts, color, r=0, axis="y", profile="cyl", rim=True, bevel=1.0, mat="metal", ao=True):
        m = self._mask(kind, pts, r)
        ma = np.asarray(m, dtype=float) / 255
        ys, xs = np.nonzero(ma > 0.5)
        if len(ys) == 0:
            return
        if ao:
            self._contact_shadow(m, ma)
        if axis == "y":
            c = np.arange(self.H, dtype=float)
            t = np.clip((c - ys.min()) / max(1, ys.max() - ys.min()), 0, 1)[:, None]
        else:
            c = np.arange(self.W, dtype=float)
            t = np.clip((c - xs.min()) / max(1, xs.max() - xs.min()), 0, 1)[None, :]
        if profile == "cyl":   # rounded metal: bright band near the lit side, dark underside
            shade = 0.55 + 0.72 * np.exp(-((t - 0.27) / 0.25) ** 2) + 0.12 * np.exp(-((t - 0.95) / 0.08) ** 2)
            spec = 80 * np.exp(-((t - 0.2) / 0.045) ** 2)
        else:                  # flat panel: gentle gradient
            shade = 1.14 - 0.32 * t
            spec = 0 * t
        col = np.array(color, dtype=float)
        rgb = col[None, None, :] * shade[..., None] + spec[..., None]
        rgb = np.broadcast_to(rgb, (self.H, self.W, 3)).copy()

        # materials
        if mat == "metal":
            br = self.brush_h if axis == "y" else self.brush_v
            rgb *= (1 + 0.16 * br + 0.22 * self.fine)[..., None]
        elif mat == "rubber":
            rgb *= (1 - 0.28 * self.knurl + 0.2 * self.fine)[..., None]
            rgb = rgb * 0.85 + col * 0.15  # rubber is less shiny
        elif mat == "paint":
            rgb *= (1 + 0.12 * self.fine)[..., None]
            inner_p = np.asarray(m.filter(ImageFilter.MinFilter(int(SS * 1.2) * 2 + 1)), float) / 255
            chips = (self.blotch > 0.16) & (ma - inner_p > 0.2)
            rgb[chips] = rgb[chips] * 0.6 + np.array(P["steel"], float) * 0.55
        elif mat == "copper":
            rgb *= (1 + 0.2 * self.brush_v + 0.15 * self.fine)[..., None]

        # bevel: darken near the silhouette edge
        inner = np.asarray(m.filter(ImageFilter.GaussianBlur(SS * 0.8)), dtype=float) / 255
        rgb *= (1 - 0.32 * bevel) + 0.32 * bevel * np.clip((inner - 0.5) * 2.2, 0, 1)[..., None]
        # rim light on top-left edges
        if rim:
            sh = max(1, int(SS * 0.55))
            shifted = np.zeros_like(ma)
            shifted[sh:, sh:] = ma[:-sh, :-sh]
            edge = np.clip(ma - shifted, 0, 1)
            rgb += edge[..., None] * (95 if mat != "rubber" else 40)
        self.rgb = self.rgb * (1 - ma[..., None]) + rgb * ma[..., None]
        self.a = np.maximum(self.a, ma)

    def line(self, p0, p1, color, width=0.6):
        m = Image.new("L", (self.W, self.H), 0)
        ImageDraw.Draw(m).line([(p0[0] * SS, p0[1] * SS), (p1[0] * SS, p1[1] * SS)], fill=255,
                               width=max(1, int(width * SS)))
        ma = np.asarray(m, dtype=float)[..., None] / 255
        self.rgb = self.rgb * (1 - ma) + np.array(color, float) * ma

    def groove(self, p0, p1, width=0.45):
        """Engraved panel line: dark line with a light line just below it."""
        self.line(p0, p1, (30, 29, 30), width)
        self.line((p0[0] + width * 0.3, p0[1] + width * 0.95), (p1[0] + width * 0.3, p1[1] + width * 0.95),
                  (176, 174, 168), width * 0.55)

    def vents(self, x, y, n, dx, length, width=0.7, vertical=True):
        for k in range(n):
            if vertical:
                self.groove((x + k * dx, y), (x + k * dx, y + length), width)
            else:
                self.groove((x, y + k * dx), (x + length, y + k * dx), width)

    def bolt(self, x, y, r=0.9):
        self.part("ellipse", [(x - r, y - r), (x + r, y + r)], P["steel"], bevel=0.8, ao=True)
        self.line((x - r * 0.5, y - r * 0.5), (x + r * 0.5, y + r * 0.5), (60, 58, 58), max(0.25, r * 0.35))

    def rivets(self, x0, y0, x1, y1, n, r=0.6):
        for k in range(n):
            f = k / max(1, n - 1)
            self.bolt(x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, r)

    def cable(self, pts, width=1.4):
        """Cable as a polyline with a highlight streak."""
        for a, b in zip(pts, pts[1:]):
            self.line(a, b, P["cable"], width)
        for a, b in zip(pts, pts[1:]):
            self.line((a[0] - width * 0.15, a[1] - width * 0.2), (b[0] - width * 0.15, b[1] - width * 0.2),
                      (110, 106, 102), width * 0.25)
        m = Image.new("L", (self.W, self.H), 0)
        ImageDraw.Draw(m).line([(x * SS, y * SS) for x, y in pts], fill=255, width=int(width * SS))
        self.a = np.maximum(self.a, np.asarray(m, float) / 255)

    def light(self, kind, pts, color, radius=3, strength=1.0, core=True):
        """Self-lit element (emitter, LED): solid core + additive bloom."""
        m = self._mask(kind, pts)
        ma = np.asarray(m, dtype=float) / 255
        if core:
            hot = np.array(color, float) * 0.6 + 255 * 0.4
            # slight inner gradient so lights aren't flat
            hot = hot[None, None, :] * (0.85 + 0.15 * (1 - np.linspace(0, 1, self.H)))[:, None, None]
            self.rgb = self.rgb * (1 - ma[..., None]) + hot * ma[..., None]
            self.a = np.maximum(self.a, ma)
        bl = np.asarray(m.filter(ImageFilter.GaussianBlur(radius * SS)), dtype=float) / 255
        self.glow += bl[..., None] * np.array(color, float) * strength * 2.2

    def led(self, x, y, color=None, r=0.8):
        self.part("ellipse", [(x - r * 1.5, y - r * 1.5), (x + r * 1.5, y + r * 1.5)], P["dark"], bevel=0.5)
        self.light("ellipse", [(x - r, y - r), (x + r, y + r)], color or P["amber"], radius=0.9, strength=0.5)

    # ----- finishing
    def finish(self, angle=0, outline=0.8, grime=True):
        rgb = self.rgb.copy()
        if grime:
            rgb *= (1 + 0.25 * self.fine + 0.75 * self.coarse)[..., None]
            rgb += np.dstack([self.blotch * 34, self.blotch * 22, self.blotch * 4])    # warm dirt / clean metal
            am0 = Image.fromarray((self.a * 255).astype("uint8"))
            inner = np.asarray(am0.filter(ImageFilter.MinFilter(int(SS * 0.7) * 2 + 1)), float) / 255
            rim = np.clip(self.a - inner, 0, 1) * (self.fine > 0.12)
            rgb += rim[..., None] * 60                                                 # edge wear
        rgb = np.clip(rgb, 0, 255)
        am = Image.fromarray((self.a * 255).astype("uint8"))
        k = int(outline * SS) * 2 + 1
        ol = np.asarray(am.filter(ImageFilter.MaxFilter(k)).filter(ImageFilter.GaussianBlur(SS * 0.25)), float) / 255
        out_rgb = rgb * self.a[..., None] + np.array(P["outline"], float) * np.clip(ol - self.a, 0, 1)[..., None]
        alpha = np.maximum(self.a, ol)
        out_rgb = out_rgb + self.glow
        ga = np.clip(self.glow.max(axis=2) / 255, 0, 1) * 0.85
        alpha = np.maximum(alpha, ga)
        img = Image.fromarray(np.dstack([np.clip(out_rgb, 0, 255), np.clip(alpha * 255, 0, 255)]).astype("uint8"), "RGBA")
        if angle:
            img = img.rotate(angle, resample=Image.BICUBIC, expand=True)
        return fit(img)


def fit(img, margin=1):
    """Crop to content and scale into a SIZE x SIZE icon, centred."""
    img = img.crop(img.getbbox())
    box = SIZE - 2 * margin
    s = box / max(img.size)
    w, h = max(1, round(img.size[0] * s)), max(1, round(img.size[1] * s))
    mid = img.resize((w * 2, h * 2), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.2, percent=70, threshold=1))
    small = mid.resize((w, h), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=0.6, percent=55, threshold=1))
    out = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    out.alpha_composite(small, ((SIZE - w) // 2, (SIZE - h) // 2))
    return out


# ===================================================== designs (side view, muzzle to the right)
ANG = 36


def emitter(c, x0, y0, x1, y1, glow_color=None, radius=3.0):
    """Copper emitter head with fins and a glowing tip."""
    c.part("rect", [(x0, y0), (x1, y1)], P["copper"], r=1.2, mat="copper")
    for k in range(1, 4):
        x = x0 + (x1 - x0) * k / 4
        c.groove((x, y0 + 0.8), (x, y1 - 0.8), 0.4)
    h = (y1 - y0) * 0.32
    cy = (y0 + y1) / 2
    c.light("ellipse", [(x1 - 1.5, cy - h), (x1 + 3, cy + h)], glow_color or P["orange"], radius=radius)


def draw_type1():
    c = Canvas(72, 44, seed=11)
    c.part("poly", [(6, 14), (50, 10), (62, 14), (64, 28), (52, 34), (10, 36), (4, 28)], P["gunmetal"])
    c.part("poly", [(10, 12), (48, 9), (58, 12), (12, 19)], P["steel"], profile="flat")          # top plate
    c.groove((10, 19.5), (58, 15)); c.groove((10, 26), (60, 24))
    c.part("rect", [(15, 20.5), (36, 27.5)], P["dark"], r=1, profile="flat")                    # display bezel
    c.light("rect", [(17, 22), (34, 26)], P["orange"], radius=1.1, strength=0.45)
    for k in range(4):
        c.part("rect", [(39 + k * 4.2, 20.5), (42 + k * 4.2, 23)], P["rubber"], r=0.6, mat="rubber")  # buttons
    c.led(56, 21.5, P["amber"], 0.6)
    c.vents(14, 29.5, 6, 2.2, 3, 0.5)
    c.rivets(36, 31, 50, 30, 3, 0.55)
    emitter(c, 60, 13, 68, 29)
    return c.finish(angle=ANG)


def draw_type2():
    c = Canvas(98, 74, seed=12)
    c.part("poly", [(26, 36), (50, 36), (44, 64), (34, 70), (20, 68), (18, 60)], P["rubber"], mat="rubber")   # grip
    c.part("poly", [(40, 38), (50, 38), (44, 64), (40, 66)], P["dark"], profile="flat")                       # grip spine
    c.part("rect", [(30, 66), (40, 71)], P["dark"], r=1)                                                       # grip cap
    c.part("poly", [(6, 18), (74, 20), (86, 26), (86, 42), (74, 46), (12, 46), (4, 36)], P["gunmetal"])        # body
    c.part("poly", [(10, 40), (76, 40), (74, 46), (12, 46)], P["dark"], profile="flat")                        # underside
    c.part("rect", [(14, 27), (46, 37)], P["panel"], r=1.2, profile="flat", mat="paint")                       # side panel
    c.rivets(16, 28.6, 44, 28.6, 5, 0.5)
    c.vents(52, 27, 7, 2.6, 9, 0.6)                                                                            # vents
    c.groove((8, 38.5), (84, 38.5)); c.groove((50, 22), (50, 39))
    c.part("poly", [(22, 10), (76, 12), (86, 18), (84, 23), (24, 23)], P["steel"])                            # Type-1 module
    c.groove((26, 20.5), (82, 20.5), 0.4)
    for k in range(4):
        c.led(32 + k * 6, 16.2, P["amber"] if k < 3 else (120, 255, 140), 0.65)                               # setting LEDs
    c.part("rect", [(58, 13), (72, 18)], P["dark"], r=0.8, profile="flat")                                    # mode slider
    c.part("rect", [(63, 13.5), (66, 17.5)], P["steel"], r=0.5)
    c.part("rect", [(2, 20), (8, 40)], P["dark"], r=1.5)                                                       # rear cap
    emitter(c, 82, 11, 92, 25)
    return c.finish(angle=ANG)


def draw_type3():
    c = Canvas(126, 66, seed=13)
    c.part("poly", [(4, 20), (28, 20), (34, 30), (26, 50), (6, 50), (2, 36)], P["dark"])                       # stock
    c.part("poly", [(5, 40), (26, 40), (24, 50), (6, 50)], P["rubber"], mat="rubber")                          # butt pad
    c.part("poly", [(36, 34), (52, 34), (46, 58), (34, 58)], P["rubber"], mat="rubber")                        # rear grip
    c.part("poly", [(80, 34), (92, 34), (90, 54), (80, 54)], P["rubber"], mat="rubber")                        # front grip
    c.part("rect", [(22, 18), (108, 38)], P["gunmetal"], r=3)                                                  # body
    c.part("rect", [(26, 30), (60, 37)], P["panel"], r=1, profile="flat", mat="paint")
    c.part("rect", [(34, 11), (98, 20)], P["steel"], r=2)                                                      # top rail
    c.rivets(38, 15.5, 94, 15.5, 8, 0.5)
    c.part("rect", [(54, 3), (78, 12)], P["dark"], r=1.5)                                                      # sight
    c.part("ellipse", [(74, 4.5), (80, 10.5)], P["steel"], bevel=0.6)
    c.light("ellipse", [(75.5, 6), (78.5, 9)], P["orange"], radius=0.9, strength=0.5)
    c.led(58, 7.5, P["amber"], 0.6); c.led(62, 7.5, P["amber"], 0.6)
    c.vents(64, 22, 10, 3.2, 8, 0.65)                                                                          # cooling slots
    c.groove((24, 39), (106, 39))
    c.bolt(30, 24, 1.1); c.bolt(100, 24, 1.1); c.bolt(30, 34, 1.0)
    c.cable([(60, 12), (64, 18), (70, 20)], 1.1)
    emitter(c, 106, 17, 117, 37, radius=3.4)
    return c.finish(angle=ANG)


def draw_cell():
    c = Canvas(42, 58, seed=14)
    c.part("rect", [(6, 10), (36, 54)], P["gunmetal"], r=4, axis="x")
    c.part("rect", [(5, 48), (37, 55)], P["dark"], r=2, axis="x")                                              # foot ring
    c.part("ellipse", [(6, 5), (36, 15)], P["steel"], profile="flat")
    c.part("ellipse", [(10, 6.5), (32, 13.5)], P["dark"], profile="flat", bevel=0.6)
    c.part("rect", [(15, 1), (27, 10)], P["copper"], r=1.5, axis="x", mat="copper")                           # terminal
    c.groove((15.5, 4), (26.5, 4), 0.4); c.groove((15.5, 7), (26.5, 7), 0.4)
    c.part("rect", [(11, 17), (31, 45)], P["dark"], r=2, axis="x", profile="flat")                            # window
    for k in range(4):
        col = P["orange"] if k > 0 else (120, 80, 40)
        c.light("rect", [(13.5, 19.5 + k * 6.3), (28.5, 23.5 + k * 6.3)], col, radius=1.3, strength=0.5 if k else 0.1)
    c.rivets(8.5, 18, 8.5, 44, 4, 0.55); c.rivets(33.5, 18, 33.5, 44, 4, 0.55)
    c.groove((7, 47), (35, 47))
    return c.finish()


def draw_torpedo():
    c = Canvas(106, 50, seed=15)
    c.part("poly", [(14, 15), (6, 3), (24, 13)], P["dark"])                                                    # fins
    c.part("poly", [(14, 35), (6, 47), (24, 37)], P["dark"])
    c.part("poly", [(10, 13), (74, 11), (92, 25), (74, 39), (10, 37), (4, 25)], P["gunmetal"])                 # casing
    c.part("rect", [(24, 11.5), (34, 38.5)], P["steel"], r=1)                                                  # bands
    c.rivets(29, 14, 29, 36, 5, 0.55)
    c.part("rect", [(54, 11), (60, 39)], P["steel"], r=1)
    c.part("rect", [(38, 18), (50, 32)], P["panel"], r=1, profile="flat", mat="paint")                         # access panel
    c.vents(64, 16, 4, 2.4, 18, 0.6)
    c.groove((8, 25), (72, 25), 0.4)
    c.light("poly", [(74, 13), (92, 25), (74, 37)], P["red"], radius=4.8)                                     # warhead glow
    c.light("rect", [(1, 21), (7, 29)], P["orange"], radius=2.2, strength=0.6)                                # thruster
    return c.finish(angle=ANG)


def draw_torpedo_launcher():
    c = Canvas(126, 66, seed=16)
    c.part("poly", [(36, 38), (52, 38), (48, 61), (34, 61)], P["rubber"], mat="rubber")                        # grips
    c.part("poly", [(68, 38), (80, 38), (78, 55), (68, 55)], P["rubber"], mat="rubber")
    c.part("rect", [(6, 16), (104, 40)], P["gunmetal"], r=5)                                                   # tube
    c.part("rect", [(22, 30), (62, 39)], P["panel"], r=1, profile="flat", mat="paint")
    c.part("rect", [(2, 12), (18, 44)], P["dark"], r=3)                                                        # rear ring
    c.vents(5, 16, 4, 3.4, 24, 0.6)
    c.part("rect", [(98, 10), (116, 46)], P["steel"], r=3)                                                     # muzzle
    c.rivets(101, 13, 101, 43, 5, 0.6)
    c.part("ellipse", [(107, 15), (120, 41)], P["dark"], profile="flat")
    c.part("ellipse", [(109, 19), (118, 37)], P["rubber"], profile="flat", mat="rubber", bevel=0.5)
    c.light("ellipse", [(111, 22), (116.5, 34)], P["red"], radius=3, strength=0.85)
    c.part("rect", [(34, 5), (62, 16)], P["dark"], r=1.5)                                                      # targeting unit
    c.part("ellipse", [(56, 6), (63, 13)], P["steel"], bevel=0.6)
    c.light("ellipse", [(57.5, 7.5), (61.5, 11.5)], P["orange"], radius=1.0, strength=0.5)
    c.led(39, 10.5, P["amber"], 0.7); c.led(44, 10.5, P["amber"], 0.7)
    c.cable([(36, 15), (32, 19), (30, 22)], 1.2)
    c.groove((20, 22.5), (96, 22.5))
    c.light("rect", [(76, 31), (94, 34)], P["orange"], radius=1.0, strength=0.4)
    c.rivets(68, 19.5, 94, 19.5, 5, 0.55)
    return c.finish(angle=ANG)


def draw_grenade():
    # canon "phaser overload": a Type-1 phaser glowing white-hot, about to explode
    c = Canvas(78, 62, seed=17)
    c.part("poly", [(6, 22), (50, 18), (62, 22), (64, 36), (52, 42), (10, 44), (4, 36)], P["gunmetal"])
    c.part("poly", [(10, 20), (48, 17), (58, 20), (12, 27)], P["steel"], profile="flat")
    c.groove((10, 34), (60, 32))
    c.vents(14, 37.5, 6, 2.2, 3, 0.5)
    c.part("rect", [(15, 28), (36, 35)], P["dark"], r=1, profile="flat")
    c.light("rect", [(17, 29.5), (34, 33.5)], P["hot"], radius=1.5, strength=0.8)
    emitter(c, 60, 21, 68, 37, glow_color=P["hot"], radius=2)
    # glowing cracks across the casing
    for pts in [[(24, 21), (28, 26), (26, 30)], [(44, 19), (42, 25), (47, 30), (45, 36)], [(54, 24), (57, 30)]]:
        for a, b in zip(pts, pts[1:]):
            c.light("poly", [a, b, (b[0] + 0.7, b[1]), (a[0] + 0.7, a[1])], P["hot"], radius=0.9, strength=0.7)
    c.light("ellipse", [(10, 12), (66, 50)], P["orange"], radius=9, strength=0.5, core=False)                 # overload glow
    for p0, p1 in [((34, 16), (30, 3)), ((50, 18), (60, 5)), ((22, 44), (14, 58)), ((54, 42), (64, 56))]:
        c.light("poly", [p0, p1, (p1[0] + 1.3, p1[1] + 1.3)], P["hot"], radius=1.2, strength=0.8)             # arcs
    return c.finish(angle=ANG)


def draw_tower():
    c = Canvas(66, 66, seed=18)
    # base platform (3/4 view)
    c.part("poly", [(3, 46), (33, 58), (63, 46), (63, 54), (33, 65), (3, 54)], P["dark"], profile="flat")
    c.part("poly", [(3, 46), (33, 34), (63, 46), (33, 58)], P["panel"], profile="flat", mat="paint")
    c.groove((18, 40), (48, 52), 0.45); c.groove((48, 40), (18, 52), 0.45)
    c.rivets(8, 46.5, 30, 56.5, 4, 0.6); c.rivets(36, 56.5, 58, 46.5, 4, 0.6)
    c.vents(8, 51, 5, 2.4, 3, 0.5); c.vents(46, 55, 5, 2.4, 3, 0.5)
    # power coupling box + cable
    c.part("rect", [(46, 36), (58, 46)], P["gunmetal"], r=1)
    c.led(55, 39, (120, 255, 140), 0.6)
    c.cable([(48, 45), (44, 49), (38, 50)], 1.3)
    # column
    c.part("rect", [(26, 30), (40, 50)], P["gunmetal"], axis="x")
    c.vents(28.5, 38, 4, 3, 8, 0.5)
    # saucer head (ship-style phaser array)
    c.part("ellipse", [(7, 22), (59, 46)], P["gunmetal"])
    c.part("ellipse", [(13, 13), (53, 37)], P["steel"], bevel=0.7)
    c.part("ellipse", [(22, 16), (44, 27)], P["panel"], profile="flat", mat="paint", bevel=0.5)
    c.rivets(15, 30, 51, 30, 7, 0.55)
    c.light("poly", [(8, 34), (33, 40), (58, 34), (58, 37), (33, 43.5), (8, 37)], P["orange"], radius=1.8, strength=0.8)
    # emitter arm pointing up-right
    c.part("poly", [(38, 18), (55, 6), (61, 12), (46, 26)], P["dark"])
    c.groove((42, 19), (56, 9), 0.4)
    c.part("rect", [(54, 1.5), (64, 11.5)], P["copper"], r=1.5, mat="copper")
    c.light("ellipse", [(57, 0), (65, 8)], P["orange"], radius=2.6)
    return c.finish()


ICONS = {
    "type1": draw_type1, "type2": draw_type2, "type3": draw_type3, "cell": draw_cell,
    "torpedo": draw_torpedo, "torpedo-launcher": draw_torpedo_launcher,
    "grenade": draw_grenade, "tower": draw_tower,
}


def preview(images, path):
    ref_dir = os.path.expanduser("~/ref-mods/style")
    refs = []
    if os.path.isdir(ref_dir):  # optional: vanilla icons for side-by-side comparison (not shipped)
        for n in ("Pistol", "Submachine_gun", "Rocket_launcher", "Laser_turret", "Battery"):
            f = os.path.join(ref_dir, n + ".png")
            if os.path.exists(f):
                refs.append(Image.open(f).convert("RGBA"))
    row = list(images) + refs
    z = 3
    sheet = Image.new("RGBA", (len(row) * SIZE * z, SIZE * z + SIZE * 2), (49, 48, 49, 255))
    for i, im in enumerate(row):
        sheet.alpha_composite(im.resize((SIZE * z, SIZE * z), Image.NEAREST), (i * SIZE * z, 0))
        sheet.alpha_composite(im, (i * SIZE * z + SIZE, SIZE * z + SIZE // 2))  # 1:1 size below
    sheet.save(path)


def tech_icons():
    """256x256 technology icons rendered at full resolution (not upscaled item icons)."""
    global SIZE
    old = SIZE
    SIZE = 256
    out_dir = os.path.join(ROOT, "graphics", "technology")
    os.makedirs(out_dir, exist_ok=True)
    t1 = draw_type2()
    t1.save(os.path.join(out_dir, "fazery-1.png"))
    t2 = draw_type3()
    t2.save(os.path.join(out_dir, "fazery-2.png"))
    launcher = draw_torpedo_launcher()
    t3d = os.path.join(ROOT, "dist", "tower_icon_256.png")   # 3D render from tools/gen_tower.py --icon
    tower = Image.open(t3d).convert("RGBA") if os.path.exists(t3d) else draw_tower()
    comp = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    comp.alpha_composite(launcher.resize((200, 200), Image.LANCZOS), (0, 0))
    comp.alpha_composite(tower.resize((150, 150), Image.LANCZOS), (106, 106))
    comp.save(os.path.join(out_dir, "fazery-3.png"))
    SIZE = old
    return [t1, t2, comp]


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    rendered = []
    for name, fn in ICONS.items():
        if name == "tower" and os.path.exists(os.path.join(ROOT, "dist", "tower_icon_256.png")):
            img = Image.open(os.path.join(OUT, "tower.png")).convert("RGBA")   # keep the 3D-rendered icon
            rendered.append(img)
            continue
        img = fn()
        img.save(os.path.join(OUT, name + ".png"))
        rendered.append(img)
    print("icons written to", OUT)
    techs = tech_icons()
    print("technology icons written")
    if "--preview" in sys.argv:
        os.makedirs(os.path.join(ROOT, "dist"), exist_ok=True)
        p = os.path.join(ROOT, "dist", "icon_preview.png")
        preview(rendered, p)
        tp = Image.new("RGBA", (256 * 3, 256), (49, 48, 49, 255))
        for i, t in enumerate(techs):
            tp.alpha_composite(t, (i * 256, 0))
        tp.save(os.path.join(ROOT, "dist", "tech_preview.png"))
        print("preview:", p)
