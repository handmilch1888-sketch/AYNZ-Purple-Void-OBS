#!/usr/bin/env python3
"""J7YX 200 Special -- shared helpers for the purple overhaul.

Everything works on the existing pack build (extracted to a staging folder)
and never touches anything outside it.
"""
from __future__ import annotations

import json
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image

REPO = Path(__file__).resolve().parent
BASE_ZIP = REPO / "J7YX_100_Follower_Pack_1.21.11.zip"
NAME = "J7YX 200 Special"
STAGE = REPO / "J7YX_200_Special"
OUT_ZIP = REPO / "J7YX_200_Special_1.21.11.zip"
TEX = Path("assets/minecraft/textures")

# --------------------------------------------------------------------------- #
# Palette -- one source of truth for the whole pack
# --------------------------------------------------------------------------- #
VOID0 = (12, 9, 20)         # deepest void
VOID1 = (22, 15, 36)
VOID2 = (34, 22, 54)
DEEP = (52, 32, 84)
ROYAL = (84, 52, 134)
PURPLE = (124, 74, 196)
LILA = (162, 112, 228)
LAVENDER = (200, 168, 248)
SILVER = (196, 196, 214)
SILVER_HI = (236, 236, 248)

PALETTE_ORDER = [VOID0, VOID1, VOID2, DEEP, ROYAL, PURPLE, LILA, LAVENDER,
                 SILVER, SILVER_HI]


def save_png(img: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, optimize=False)


def load(path: Path) -> Image.Image:
    return Image.open(path).convert("RGBA")


# --------------------------------------------------------------------------- #
# Global blue -> purple remap
#############################################################################
# Every texture that still carries the old icy-blue identity is pushed into
# the violet range.  Only hues between 150 deg (green-cyan) and 275 deg
# (indigo) are touched, so greens (grass), browns (dirt, wood), golds and
# reds keep their colour.  Saturation/value are preserved, saturation gets a
# small boost so washed-out ice becomes a real purple instead of grey-lilac.
BLUE_LO, BLUE_HI = 150.0, 275.0
PURPLE_TARGET = 278.0


def _rgb_to_hsv(rgb: np.ndarray):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mx = rgb.max(-1)
    mn = rgb.min(-1)
    d = mx - mn
    s = np.where(mx > 1e-6, d / np.maximum(mx, 1e-6), 0.0)
    h = np.zeros_like(mx)
    m = d > 1e-6
    safe = np.maximum(d, 1e-6)
    i = m & (mx == r)
    h[i] = ((60.0 * ((g - b) / safe))[i]) % 360.0
    i = m & (mx == g) & ~(m & (mx == r))
    h[i] = ((60.0 * ((b - r) / safe)) + 120.0)[i]
    i = m & (mx == b) & ~(m & (mx == r)) & ~(m & (mx == g))
    h[i] = ((60.0 * ((r - g) / safe)) + 240.0)[i]
    return h, s, mx


def _hsv_to_rgb(h: np.ndarray, s: np.ndarray, v: np.ndarray):
    h = (h % 360.0) / 60.0
    c = v * s
    x = c * (1.0 - np.abs(h % 2.0 - 1.0))
    z = np.zeros_like(c)
    r = np.choose(np.floor(h).astype(int) % 6, [c, x, z, z, x, c])
    g = np.choose(np.floor(h).astype(int) % 6, [x, c, c, x, z, z])
    b = np.choose(np.floor(h).astype(int) % 6, [z, z, x, c, c, x])
    m = v - c
    return np.stack([r + m, g + m, b + m], -1)


def purple_shift_array(rgb: np.ndarray) -> np.ndarray:
    """rgb float 0..1 -> purple-shifted float 0..1 (alpha untouched)."""
    h, s, v = _rgb_to_hsv(rgb)
    mask = (h >= BLUE_LO) & (h <= BLUE_HI) & (s > 0.055) & (v > 0.04)
    if mask.any():
        t = (h[mask] - BLUE_LO) / (BLUE_HI - BLUE_LO)     # 0 = cyan, 1 = indigo
        new_h = PURPLE_TARGET - 6.0 + 16.0 * t
        # cyan-ish tones sit a little higher (lavender), deep blues stay violet
        h = h.copy()
        h[mask] = new_h
        s = np.where(mask, np.clip(s * 1.12, 0.0, 1.0), s)
        # a hint of extra brightness keeps the old ice highlights readable
        v = np.where(mask, np.clip(v * 1.03, 0.0, 1.0), v)
    return _hsv_to_rgb(h, s, v)


def purpleise_image(img: Image.Image, strength: float = 1.0) -> Image.Image:
    a = np.array(img.convert("RGBA")).astype(np.float32) / 255.0
    out = purple_shift_array(a[..., :3])
    if strength < 1.0:
        out = a[..., :3] * (1 - strength) + out * strength
    arr = np.concatenate([np.clip(out, 0, 1), a[..., 3:4]], -1)
    return Image.fromarray((arr * 255.0 + 0.5).astype(np.uint8), "RGBA")


# --------------------------------------------------------------------------- #
# Small pixel helpers
# --------------------------------------------------------------------------- #
def mix(c1, c2, t):
    return tuple(int(round(a + (b - a) * t)) for a, b in zip(c1, c2))


def checker_noise(seed: int, size: int = 16, step: int = 1) -> np.ndarray:
    rng = np.random.default_rng(seed)
    base = rng.random((max(1, size // step), max(1, size // step)))
    img = Image.fromarray((base * 255).astype(np.uint8), "L").resize((size, size),
                                                                     Image.NEAREST)
    return np.array(img).astype(np.float32) / 255.0


def quantise(arr: np.ndarray, palette, levels=None) -> np.ndarray:
    """Snap greyscale 0..1 (size,size) onto a colour ramp."""
    n = len(palette) - 1
    idx = np.clip((arr * (n + 1)).astype(int), 0, n)
    out = np.zeros(arr.shape + (4,), np.uint8)
    for i, c in enumerate(palette):
        m = idx == i
        out[m] = (*c, 255)
    return out


def png_bytes(img: Image.Image) -> bytes:
    buf = __import__("io").BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2) + "\n")


def extract_base() -> None:
    """Unpack the current pack build into the staging folder."""
    import shutil
    if STAGE.exists():
        shutil.rmtree(STAGE)
    STAGE.mkdir(parents=True)
    with zipfile.ZipFile(BASE_ZIP) as z:
        z.extractall(STAGE)
