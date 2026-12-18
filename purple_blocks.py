#!/usr/bin/env python3
"""Block textures for the J7YX 200 Special purple world.

Every texture here is authored from scratch on a seam-free periodic noise
field, so all of them tile in both directions (checked in build_v10.py).
"""
from __future__ import annotations

import numpy as np
from PIL import Image

from purple_core import (DEEP, LAVENDER, LILA, PURPLE, ROYAL, SILVER, SILVER_HI,
                         VOID0, VOID1, VOID2)

STONE_RAMP = [(70, 66, 84), (80, 76, 94), (90, 86, 104), (100, 96, 114),
              (112, 107, 126), (124, 118, 140)]
DEEPSLATE_RAMP = [(24, 19, 34), (31, 25, 43), (39, 32, 53), (47, 39, 63),
                  (57, 47, 75), (68, 56, 88)]
OBSIDIAN_RAMP = [(9, 7, 15), (13, 10, 20), (17, 13, 27), (22, 17, 34),
                 (28, 21, 43), (36, 27, 53)]
GLOW_RAMP = [(96, 60, 154), (124, 82, 188), (148, 104, 212), (172, 132, 230),
             (198, 166, 244), (228, 214, 252)]


def periodic_noise(size: int, freqs, seed: int, sharp: float = 1.0) -> np.ndarray:
    """Tileable 0..1 noise built from integer-frequency sinusoids."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:size, 0:size]
    out = np.zeros((size, size), np.float64)
    for fx, fy in freqs:
        ph = rng.random() * 2 * np.pi
        out += np.sin(2 * np.pi * (fx * x / size + fy * y / size) + ph)
    out -= out.min()
    out /= max(out.max(), 1e-9)
    if sharp != 1.0:
        out = out ** sharp
    return out


def ramp_image(vals: np.ndarray, ramp, levels: float = 1.0) -> np.ndarray:
    """Map 0..1 values onto a colour ramp with hard pixel steps."""
    n = int(len(ramp) * levels)
    n = max(2, min(n, len(ramp)))
    idx = np.clip((vals * n).astype(int), 0, n - 1)
    used = [ramp[min(len(ramp) - 1, int(round(i * (len(ramp) - 1) / max(1, n - 1))))]
            for i in range(n)]
    out = np.zeros(vals.shape + (4,), np.uint8)
    for i, c in enumerate(used):
        out[idx == i] = (*c, 255)
    return out


def _finish(arr: np.ndarray) -> Image.Image:
    return Image.fromarray(arr, "RGBA")


# --------------------------------------------------------------------------- #
# Stone
# --------------------------------------------------------------------------- #
def stone(seed: int = 11) -> Image.Image:
    base = periodic_noise(16, [(1, 1), (1, 2), (2, 1), (2, 3)], seed)
    detail = periodic_noise(16, [(4, 1), (3, 4), (5, 2)], seed + 1)
    vals = 0.72 * base + 0.28 * detail
    vals = (vals - vals.min()) / (vals.max() - vals.min())
    vals = np.clip(0.18 + 0.74 * vals, 0, 1)
    arr = ramp_image(vals, STONE_RAMP, levels=6)
    # a handful of discreet lavender flecks, only where the noise peaks
    flat = vals.ravel().argsort()[::-1][:7]
    for i in flat:
        y, x = divmod(int(i), 16)
        if arr[y, x, 0] > 100:
            arr[y, x] = (132, 118, 152, 255)
    return _finish(arr)


def smooth_stone(seed: int = 12) -> Image.Image:
    base = periodic_noise(16, [(1, 0), (0, 1), (1, 1)], seed)
    band = 0.5 + 0.5 * np.sin(np.linspace(0, 4 * np.pi, 16, endpoint=False))[:, None]
    vals = 0.46 + 0.22 * base + 0.10 * band
    return _finish(ramp_image(vals, STONE_RAMP, levels=3))


# --------------------------------------------------------------------------- #
# Deepslate
# --------------------------------------------------------------------------- #
def deepslate(seed: int = 21, top: bool = False) -> Image.Image:
    if top:
        base = periodic_noise(16, [(2, 2), (3, 1), (1, 3), (4, 3)], seed)
        detail = periodic_noise(16, [(5, 4), (4, 5)], seed + 3)
        vals = 0.65 * base + 0.35 * detail
    else:  # vertical grain, like the real thing
        base = periodic_noise(16, [(4, 0), (5, 1), (3, 0), (6, 1)], seed)
        detail = periodic_noise(16, [(6, 2), (2, 1)], seed + 2)
        vals = 0.7 * base + 0.3 * detail
    vals = (vals - vals.min()) / (vals.max() - vals.min())
    arr = ramp_image(vals, DEEPSLATE_RAMP, levels=5)
    # a single quiet energy vein that wraps with the texture
    yy, xx = np.mgrid[0:16, 0:16]
    vein = ((xx * 3 - yy) % 16) == 0
    vein2 = ((xx * 3 - yy) % 16) == 1
    arr[vein] = (78, 55, 112, 255)
    arr[vein2 & (vals < 0.55)] = (62, 43, 90, 255)
    return _finish(arr)


# --------------------------------------------------------------------------- #
# Obsidian -- clean void
# --------------------------------------------------------------------------- #
def obsidian(seed: int = 31) -> Image.Image:
    base = periodic_noise(16, [(1, 2), (2, 1), (2, 2)], seed)
    detail = periodic_noise(16, [(3, 3), (4, 2)], seed + 1)
    vals = 0.8 * base + 0.2 * detail
    arr = ramp_image(vals, OBSIDIAN_RAMP, levels=4)
    # one smooth energy vein that wraps in both directions, plus a dim echo
    yy, xx = np.mgrid[0:16, 0:16]
    d1 = ((yy + xx) % 16)
    arr[d1 == 0] = (70, 45, 102, 255)
    arr[d1 == 1] = (48, 31, 70, 255)
    d2 = ((yy - xx) % 16)
    arr[(d2 == 0) & (vals > 0.55)] = (38, 26, 56, 255)
    return _finish(arr)


# --------------------------------------------------------------------------- #
# Glowstone -- purple panels
# --------------------------------------------------------------------------- #
def glowstone(seed: int = 41) -> Image.Image:
    arr = np.zeros((16, 16, 4), np.uint8)
    rng = np.random.default_rng(seed)
    panel = 8
    for py in range(0, 16, panel):
        for px in range(0, 16, panel):
            v = 0.55 + 0.35 * rng.random()
            for y in range(py, py + panel):
                for x in range(px, px + panel):
                    t = v - 0.18 * ((x - px) + (y - py)) / (2 * panel)
                    idx = int(np.clip(t * (len(GLOW_RAMP) - 1), 0, len(GLOW_RAMP) - 1))
                    arr[y, x] = (*GLOW_RAMP[idx], 255)
            # one bright core per panel
            cx, cy = px + rng.integers(2, panel - 1), py + rng.integers(2, panel - 1)
            arr[cy, cx] = (*SILVER_HI, 255)
            arr[cy, cx - 1] = (*LAVENDER, 255)
            arr[cy - 1, cx] = (*LAVENDER, 255)
    # dark separating grid
    for i in range(16):
        arr[0, i] = arr[8, i] = arr[i, 0] = (18, 13, 28, 255)
        arr[7, i] = arr[15, i] = arr[i, 7] = (26, 18, 40, 255)
        arr[i, 15] = (26, 18, 40, 255)
    return _finish(arr)


# --------------------------------------------------------------------------- #
# Palette transfer for the derived blocks (bricks, cobble, ...)
# --------------------------------------------------------------------------- #
def recolour_luma(img: Image.Image, ramp, gamma: float = 1.0,
                  keep_alpha: bool = True) -> Image.Image:
    a = np.array(img.convert("RGBA")).astype(np.float32)
    lum = (0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]) / 255.0
    if gamma != 1.0:
        lum = lum ** gamma
    n = len(ramp) - 1
    idx = np.clip((lum * n + 0.5).astype(int), 0, n)
    out = np.zeros_like(a)
    for i, c in enumerate(ramp):
        m = idx == i
        out[m, 0], out[m, 1], out[m, 2] = c
    out[..., 3] = a[..., 3] if keep_alpha else 255
    return Image.fromarray(out.astype(np.uint8), "RGBA")
