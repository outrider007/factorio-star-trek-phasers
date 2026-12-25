#!/usr/bin/env python3
"""Procedural effect sprites (HR, additive). Sizes/frame counts must match config/visuals.lua `sprites`.

Beam / impact / disintegrate / stun sheets are mostly white so the game can tint them with the beam style
colour. Torpedo and explosions carry their own (canon red-orange) colours.
Run: python3 tools/gen_fx.py [--preview]
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT_BEAM = os.path.join(ROOT, "graphics", "entity", "beam")
OUT_FX = os.path.join(ROOT, "graphics", "entity", "fx")
rng = np.random.default_rng(42)


# ----------------------------------------------------------------------------- helpers
def grid(w, h):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    return x - (w - 1) / 2, y - (h - 1) / 2


def to_img(rgb, a):
    """rgb in 0..1 (light colour), a in 0..1 (intensity). Stored straight-alpha for additive blending."""
    rgb = np.clip(rgb, 0, 1); a = np.clip(a, 0, 1)
    return Image.fromarray(np.dstack([rgb * 255, a[..., None] * 255]).astype(np.uint8), "RGBA")


def mono(intensity, hot=0.0):
    """White light whose core is hotter (stays white after tinting thanks to `hot`)."""
    i = np.clip(intensity, 0, None)
    a = 1 - np.exp(-i * 1.6)
    c = np.ones(i.shape + (3,), np.float32)
    return c, a


def colour(intensity, stops):
    """Map intensity to colour via gradient stops [(t, (r,g,b)), ...], t ascending in 0..1."""
    i = np.clip(intensity, 0, 1)
    out = np.zeros(i.shape + (3,), np.float32)
    for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
        m = (i >= t0) & (i <= t1)
        f = ((i - t0) / max(1e-6, t1 - t0))[m][:, None]
        out[m] = np.asarray(c0) * (1 - f) + np.asarray(c1) * f
    return out / 255


def rays(x, y, n, phase, sharp=8.0):
    ang = np.arctan2(y, x)
    return np.abs(np.cos((ang + phase) * n / 2)) ** sharp


def sheet(frames, line_length):
    w, h = frames[0].size
    rows = math.ceil(len(frames) / line_length)
    out = Image.new("RGBA", (w * line_length, h * rows), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        out.paste(f, ((i % line_length) * w, (i // line_length) * h))
    return out


def blur(a, r):
    img = Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8))
    return np.asarray(img.filter(ImageFilter.GaussianBlur(r)), np.float32) / 255


# ----------------------------------------------------------------------------- beam
def beam_body(core=False):
    """64x48, 8 frames, tiles horizontally (all x-periodic terms use whole periods of 64 px)."""
    W, H, F = 64, 48, 8
    x, y = grid(W, H)
    xx = np.arange(W, dtype=np.float32)[None, :] * np.ones((H, 1), np.float32)
    frames = []
    for f in range(F):
        ph = 2 * math.pi * f / F
        wob = 1.2 * np.sin(2 * math.pi * xx / 64 * 2 + ph) + 0.6 * np.sin(2 * math.pi * xx / 64 * 5 - 2 * ph)
        pulse = 1 + 0.18 * np.sin(2 * math.pi * xx / 64 * 3 - ph * 2) + 0.08 * np.sin(2 * math.pi * xx / 64 * 7 + ph)
        if core:
            i = 2.2 * np.exp(-((y - wob * 0.25) / 1.6) ** 2) * pulse
            c, a = mono(i)
        else:
            glow = 0.9 * np.exp(-((y - wob * 0.5) / 6.0) ** 2) + 0.45 * np.exp(-((y - wob) / 9.0) ** 2)
            ripple = 0.25 * np.exp(-((y - wob * 0.7) / 4.0) ** 2) * (0.5 + 0.5 * np.sin(2 * math.pi * xx / 64 * 4 + ph * 3))
            edge = np.clip(1 - (np.abs(y) / 23.5) ** 4, 0, 1)            # fade out before the frame edge
            i = (glow + ripple) * pulse * edge
            c, a = mono(i)
            a = a * 0.85
        frames.append(to_img(c, a))
    return frames


def flare(size, F, n_rays, spike, falloff, seed, spin=0.15):
    """Muzzle / beam-end flare: radial core + rotating spiky rays + flicker."""
    x, y = grid(size, size)
    r = np.sqrt(x * x + y * y) / (size / 2)
    r_ = np.random.default_rng(seed)
    frames = []
    for f in range(F):
        fl = 0.85 + 0.3 * r_.random()
        core = np.exp(-(r / 0.12) ** 2) * 2.0
        halo = np.exp(-(r / falloff) ** 1.5) * 0.9
        rr = rays(x, y, n_rays, f * spin + r_.random() * 0.3, sharp=10) * np.exp(-(r / spike) ** 1.2)
        rr2 = rays(x, y, n_rays * 2 - 1, -f * spin * 1.7, sharp=16) * np.exp(-(r / (spike * 0.6)) ** 1.2) * 0.5
        window = np.clip(1 - r ** 2, 0, 1) ** 2                              # no hard square edge
        c, a = mono((core + halo + rr + rr2) * fl * window)
        frames.append(to_img(c, a))
    return frames


# ----------------------------------------------------------------------------- impacts
def impact():
    S, F = 128, 12
    x, y = grid(S, S)
    r = np.sqrt(x * x + y * y) / (S / 2)
    ang = np.arctan2(y, x)
    n = 14
    spark_ang = rng.random(n) * 2 * math.pi
    spark_spd = 0.5 + rng.random(n) * 0.5
    frames = []
    for f in range(F):
        t = f / (F - 1)
        flash = np.exp(-(r / (0.12 + 0.1 * t)) ** 2) * 2.2 * (1 - t) ** 1.5
        ring_r = 0.15 + 0.6 * t ** 0.7
        ring = np.exp(-((r - ring_r) / (0.04 + 0.03 * t)) ** 2) * 0.9 * (1 - t) ** 1.2
        sparks = np.zeros_like(r)
        for a0, sp in zip(spark_ang, spark_spd):
            d = sp * (0.15 + 0.8 * t)
            px, py = math.cos(a0) * d * S / 2, math.sin(a0) * d * S / 2
            # streak along the direction of travel
            along = (x - px) * math.cos(a0) + (y - py) * math.sin(a0)
            across = -(x - px) * math.sin(a0) + (y - py) * math.cos(a0)
            sparks += np.exp(-(across / 1.2) ** 2 - (along / (3 + 6 * (1 - t))) ** 2) * (1 - t) * 1.3
        c, a = mono((flash + ring + sparks) * np.clip(1 - r ** 2, 0, 1))
        frames.append(to_img(c, a))
    return frames


def stun():
    """Crackling electric ring (blue-white), loops."""
    S, F = 64, 8
    x, y = grid(S, S)
    r = np.sqrt(x * x + y * y) / (S / 2)
    ang = np.arctan2(y, x)
    frames = []
    for f in range(F):
        rr = np.random.default_rng(100 + f)
        i = np.exp(-((r - 0.55) / 0.08) ** 2) * (0.4 + 0.6 * rays(x, y, 7, f * 0.9, 4))
        # jagged arcs
        for k in range(4):
            a0 = rr.random() * 2 * math.pi
            jag = 0.55 + 0.12 * np.sin(ang * 23 + rr.random() * 6) * np.sin(ang * 11)
            arc = np.exp(-((r - jag) / 0.03) ** 2) * np.exp(-(((ang - a0 + math.pi) % (2 * math.pi) - math.pi) / 0.5) ** 2)
            i = i + arc * 1.5
        i = i + np.exp(-(r / 0.25) ** 2) * 0.25
        a = 1 - np.exp(-i * 1.8)
        col = np.dstack([0.75 + 0.25 * a, 0.88 + 0.12 * a, np.ones_like(a)])
        frames.append(to_img(col, a))
    return frames


def disintegrate():
    """Target glows white-hot, then dissolves into rising sparks. 128x160, 16 frames."""
    W, H, F = 128, 160, 16
    x, y = grid(W, H)
    body = np.exp(-((x / 26) ** 2 + ((y - 30) / 22) ** 2) ** 1.4)          # blob where the target stood
    noise = blur(np.random.default_rng(7).random((H, W)).astype(np.float32), 3)
    noise = (noise - noise.min()) / (noise.max() - noise.min())
    n_p = 90
    px0 = (np.random.default_rng(8).random(n_p) - 0.5) * 50
    py0 = 30 + (np.random.default_rng(9).random(n_p) - 0.5) * 40
    vy = 20 + np.random.default_rng(10).random(n_p) * 60
    vx = (np.random.default_rng(11).random(n_p) - 0.5) * 18
    frames = []
    for f in range(F):
        t = f / (F - 1)
        glow_phase = min(1, t / 0.3)
        dissolve = np.clip((t - 0.2) / 0.6, 0, 1)
        mask = body * (noise > dissolve).astype(np.float32)
        i = mask * (0.6 + 1.6 * glow_phase) * (1 - dissolve * 0.6)
        i = i + np.exp(-((x / 40) ** 2 + ((y - 30) / 36) ** 2)) * 0.6 * glow_phase * (1 - t)     # halo
        parts = np.zeros_like(x)
        if t > 0.15:
            tp = (t - 0.15) / 0.85
            for k in range(n_p):
                cx, cy = px0[k] + vx[k] * tp, py0[k] - vy[k] * tp
                parts += np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / 2.2) * (1 - tp) * 1.4
        c, a = mono(i + parts)
        frames.append(to_img(c, a))
    return frames


# ----------------------------------------------------------------------------- torpedo + explosions
RED_STOPS = [(0, (60, 0, 0)), (0.35, (220, 40, 10)), (0.65, (255, 120, 40)), (0.85, (255, 210, 150)), (1, (255, 255, 240))]


def torpedo():
    S, F = 64, 8
    x, y = grid(S, S)
    r = np.sqrt(x * x + y * y) / (S / 2)
    frames = []
    for f in range(F):
        fl = 0.9 + 0.2 * math.sin(f * 2.1)
        core = np.exp(-(r / 0.16) ** 2)
        halo = np.exp(-(r / 0.45) ** 1.6) * 0.55
        sp = rays(x, y, 4, f * 0.35, 18) * np.exp(-(r / 0.85) ** 1.3) * 0.7
        sp2 = rays(x, y, 4, f * 0.35 + math.pi / 4, 24) * np.exp(-(r / 0.55) ** 1.3) * 0.45
        i = np.clip((core + halo + sp + sp2) * fl * np.clip(1 - r ** 2, 0, 1) ** 2, 0, 1.2)
        col = colour(i / 1.2, RED_STOPS)
        a = np.clip(i * 1.3, 0, 1)
        frames.append(to_img(col, a))
    return frames


def explosion(S, F, stops, n_arcs=0, seed=3, ring_strength=0.8):
    x, y = grid(S, S)
    r = np.sqrt(x * x + y * y) / (S / 2)
    ang = np.arctan2(y, x)
    nz = blur(np.random.default_rng(seed).random((S, S)).astype(np.float32), S / 40)
    nz = (nz - nz.min()) / (nz.max() - nz.min())
    rr = np.random.default_rng(seed + 1)
    arcs = [(rr.random() * 2 * math.pi, 0.4 + rr.random() * 0.5) for _ in range(n_arcs)]
    frames = []
    for f in range(F):
        t = f / (F - 1)
        flash = np.exp(-(r / 0.25) ** 2) * 2.0 * max(0, 1 - t * 3)
        radius = 0.2 + 0.65 * (1 - (1 - t) ** 2.2)
        fire = np.exp(-(r / radius) ** 4) * (0.55 + 0.6 * nz) * (1 - t) ** 1.1 * 1.4
        ring = np.exp(-((r - radius * 1.05) / (0.03 + 0.05 * t)) ** 2) * ring_strength * (1 - t) ** 0.8
        i = flash + fire + ring
        for a0, ln in arcs:
            if t < 0.6:
                d = ((ang - a0 + math.pi) % (2 * math.pi)) - math.pi
                jag = 0.02 * np.sin(r * 60 + a0 * 5)
                i = i + np.exp(-((d - jag) / 0.025) ** 2) * (r < ln * (0.3 + t)) * (1 - t / 0.6) * 1.5
        col = colour(np.clip(i / 1.6, 0, 1), stops)
        a = np.clip(i, 0, 1)
        frames.append(to_img(col, a))
    return frames


OVERLOAD_STOPS = [(0, (70, 20, 0)), (0.3, (230, 110, 20)), (0.6, (255, 190, 90)), (0.85, (255, 240, 200)), (1, (255, 255, 255))]


def main():
    os.makedirs(OUT_BEAM, exist_ok=True); os.makedirs(OUT_FX, exist_ok=True)
    out = {}
    out["beam/body"] = (beam_body(False), 8)
    out["beam/core"] = (beam_body(True), 8)
    out["beam/start"] = (flare(96, 8, 4, 0.55, 0.3, 1), 8)
    out["beam/end"] = (flare(96, 8, 6, 0.75, 0.35, 2, spin=0.4), 8)
    out["fx/impact"] = (impact(), 6)
    out["fx/stun"] = (stun(), 8)
    out["fx/disintegrate"] = (disintegrate(), 8)
    out["fx/torpedo"] = (torpedo(), 8)
    out["fx/photon-explosion"] = (explosion(256, 16, RED_STOPS, 0, 3), 8)
    out["fx/overload-explosion"] = (explosion(192, 16, OVERLOAD_STOPS, 7, 5, 0.5), 8)
    for name, (frames, ll) in out.items():
        sheet(frames, ll).save(os.path.join(ROOT, "graphics", "entity", name + ".png"))
        print("written", name, frames[0].size, len(frames))
    if "--preview" in sys.argv:
        preview(out)


def preview(out):
    """Frames composited additively on dark ground, tinted Voyager orange where the game would tint."""
    tint = np.array([1.0, 0.45, 0.2])
    rows = []
    for name, (frames, _) in out.items():
        tinted = name.startswith("beam") or name in ("fx/impact", "fx/disintegrate")
        step = max(1, len(frames) // 8)
        sel = frames[::step][:8]
        h = max(f.size[1] for f in sel)
        w = sum(f.size[0] for f in sel)
        row = np.zeros((h, w, 3), np.float32) + np.array([60, 52, 40])
        xo = 0
        for f in sel:
            a = np.asarray(f, np.float32)
            add = a[..., :3] * (a[..., 3:] / 255)
            if tinted:
                add = add * tint
            row[:a.shape[0], xo:xo + a.shape[1]] += add
            xo += a.shape[1]
        rows.append(Image.fromarray(np.clip(row, 0, 255).astype(np.uint8)))
    W = max(r.size[0] for r in rows); H = sum(r.size[1] for r in rows)
    sheet_img = Image.new("RGB", (W, H), (20, 20, 20))
    yo = 0
    for r in rows:
        sheet_img.paste(r, (0, yo)); yo += r.size[1]
    p = os.path.join(ROOT, "dist", "fx_preview.png")
    sheet_img.save(p)
    print("preview:", p)


if __name__ == "__main__":
    main()
