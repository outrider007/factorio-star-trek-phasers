#!/usr/bin/env python3
"""Synthesizes all weapon / effect sounds (original, Star Trek-inspired) and encodes them to OGG via ffmpeg.
Run: python3 tools/gen_sounds.py   -- tweak the parameters below to change a sound, or replace the .ogg files.
Names must match config/visuals.lua `sounds`."""
import os
import subprocess
import wave

import numpy as np

OUT = os.path.join(os.path.dirname(__file__), "..", "sound")
SR = 44100
rng = np.random.default_rng(7)  # fixed seed: reproducible output


def t_axis(dur):
    return np.arange(int(SR * dur)) / SR


def osc(freq, dur, fm_rate=0.0, fm_depth=0.0):
    """Sine with a (possibly time-varying) frequency array/float and optional vibrato."""
    t = t_axis(dur)
    f = np.broadcast_to(np.asarray(freq, float), t.shape)
    if fm_rate:
        f = f * (1 + fm_depth * np.sin(2 * np.pi * fm_rate * t))
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def glide(f0, f1, dur, shape=1.0):
    t = t_axis(dur)
    return f0 + (f1 - f0) * (t / dur) ** shape


def env(n, attack=0.01, release=0.2, hold_curve=0.0):
    e = np.ones(n)
    a = max(1, int(SR * attack)); r = max(1, int(SR * release))
    e[:a] = np.linspace(0, 1, a)
    e[-r:] *= np.linspace(1, 0, r) ** 2
    if hold_curve:
        e *= np.exp(-hold_curve * np.arange(n) / SR)
    return e


def band(x, lo, hi):
    """Band-pass via FFT mask with soft edges."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    m = np.clip((f - lo * 0.8) / (lo * 0.2 + 1e-9), 0, 1) * np.clip((hi * 1.25 - f) / (hi * 0.25), 0, 1)
    return np.fft.irfft(X * m, len(x))


def noise(dur):
    return rng.standard_normal(int(SR * dur))


def mix(*parts):
    n = max(len(p) for p in parts)
    out = np.zeros(n)
    for p in parts:
        out[:len(p)] += p
    return out


def save(name, x, gain=0.85):
    x = np.tanh(x / (np.max(np.abs(x)) + 1e-9) * 1.4) / np.tanh(1.4)    # gentle saturation
    x = x * gain
    wav = os.path.join(OUT, name + ".wav")
    with wave.open(wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-c:a", "libvorbis", "-q:a", "5",
                    os.path.join(OUT, name + ".ogg")], check=True)
    os.remove(wav)


# ----------------------------------------------------------------------------- phasers
def phaser(dur, f0, f1, buzz_hz, buzz, sizzle, shimmer_hz, sub=0.0):
    """Sustained phaser beam: a whining tone with harsh FM buzz, shimmering tremolo and sizzle."""
    t = t_axis(dur)
    f = glide(f0, f1, dur, 0.7)
    tone = osc(f, dur, buzz_hz, buzz) * 0.6 + osc(f * 2.01, dur, buzz_hz, buzz) * 0.25 + osc(f * 0.5, dur) * 0.2
    trem = 0.72 + 0.28 * np.sin(2 * np.pi * shimmer_hz * t)
    sz = band(noise(dur), 2500, 9000) * sizzle
    low = osc(glide(110, 70, dur), dur) * sub
    return (tone * trem + sz + low) * env(len(t), 0.012, dur * 0.3)


def gen_phasers():
    save("phaser-stun", phaser(0.42, 2100, 1800, 55, 0.012, 0.10, 34))
    save("phaser-kill", phaser(0.55, 1500, 1250, 62, 0.025, 0.22, 26))
    d = phaser(0.75, 1000, 760, 48, 0.04, 0.45, 19, sub=0.5)
    crackle = band(noise(0.75) * (rng.random(int(SR * 0.75)) > 0.985) * 6, 1500, 8000)
    save("phaser-disintegrate", mix(d, crackle * env(len(crackle), 0.2, 0.3)))
    hum = osc(220, 0.95) * 0.25 + osc(330, 0.95) * 0.1
    save("tower", mix(phaser(0.95, 1250, 1100, 58, 0.03, 0.25, 22, sub=0.35), hum * env(len(hum), 0.05, 0.3)))


# ----------------------------------------------------------------------------- torpedo + explosions
def gen_torpedo():
    dur = 1.0
    t = t_axis(dur)
    thump = osc(glide(140, 45, dur, 0.3), dur) * env(len(t), 0.002, 0.6, hold_curve=5)
    whoosh = band(noise(dur), 300, 2500) * np.linspace(0.2, 1.0, len(t)) ** 2 * env(len(t), 0.08, 0.4)
    photon = osc(glide(420, 1900, dur, 1.8), dur, 30, 0.02) * 0.35 * env(len(t), 0.15, 0.35)
    save("torpedo", thump * 1.3 + whoosh * 0.9 + photon)


def boom(dur, low_hz, bright):
    t = t_axis(dur)
    sub = osc(glide(low_hz * 1.6, low_hz * 0.6, dur, 0.4), dur) * env(len(t), 0.003, dur * 0.6, hold_curve=2.5)
    body = band(noise(dur), 40, 900) * env(len(t), 0.002, dur * 0.7, hold_curve=3.5)
    crack = band(noise(dur), 1500, 8000) * env(len(t), 0.001, dur * 0.5, hold_curve=9) * bright
    return sub * 2.2 + body * 1.8 + crack


def gen_explosions():
    tail = band(noise(1.9) * (rng.random(int(SR * 1.9)) > 0.99) * 5, 800, 6000) * np.linspace(1, 0, int(SR * 1.9)) ** 2
    save("photon-explosion", mix(boom(1.9, 55, 0.18), tail * 0.15), gain=0.9)
    whine_d = 0.35
    whine = osc(glide(900, 3200, whine_d, 1.5), whine_d, 40, 0.02) * env(int(SR * whine_d), 0.02, 0.02) * 0.6
    b = boom(1.3, 70, 0.35)
    arcs = band(noise(1.3) * (rng.random(int(SR * 1.3)) > 0.97) * 4, 2000, 9000) * env(int(SR * 1.3), 0.01, 0.6)
    save("overload", np.concatenate([whine, mix(b, arcs * 0.35)]), gain=0.9)


def gen_ui():
    beeps = []
    for f in (1250, 1870):
        d = 0.055
        beeps.append((osc(f, d) * 0.8 + osc(f * 2, d) * 0.15) * env(int(SR * d), 0.004, 0.03))
        beeps.append(np.zeros(int(SR * 0.012)))
    save("mode-switch", np.concatenate(beeps), gain=0.6)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for old in ("phaser.ogg",):
        p = os.path.join(OUT, old)
        if os.path.exists(p):
            os.remove(p)
    gen_phasers(); gen_torpedo(); gen_explosions(); gen_ui()
    print("sounds written to", os.path.abspath(OUT))
