#!/usr/bin/env python3
"""Items, glint and entities for the J7YX 200 Special purple pack."""
from __future__ import annotations

import numpy as np
from PIL import Image, ImageFilter

from purple_core import (DEEP, LAVENDER, LILA, PURPLE, ROYAL, SILVER, SILVER_HI,
                         VOID0, purpleise_image)

TOTEM_RAMP = [(52, 32, 84), (66, 42, 104), (86, 54, 132), (108, 70, 166),
              (138, 94, 200), (168, 120, 232), (198, 164, 246), (238, 236, 250)]


# --------------------------------------------------------------------------- #
# Totem of Undying -- purple body, lila eyes with silver glitter
# --------------------------------------------------------------------------- #
def totem(img: Image.Image) -> Image.Image:
    a = np.array(img.convert("RGBA")).astype(np.float32)
    lum = (0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]) / 255.0
    n = len(TOTEM_RAMP) - 1
    idx = np.clip((lum * n + 0.35).astype(int), 0, n)
    out = a.copy()
    for i, c in enumerate(TOTEM_RAMP):
        m = (idx == i) & (a[..., 3] > 0)
        out[m, 0], out[m, 1], out[m, 2] = c

    # eyes: four pixels per eye, lila core + a silver sparkle that stays inside
    # the eye so the shape of the totem does not change
    eyes = {(5, 5): (206, 202, 220), (6, 5): LAVENDER, (5, 6): LILA, (6, 6): PURPLE,
            (10, 5): (206, 202, 220), (9, 5): LAVENDER, (10, 6): LILA, (9, 6): PURPLE,
            # one dim sparkle under each eye -> four silver pixels in total
            (6, 7): (150, 146, 174), (9, 7): (150, 146, 174)}
    for (x, y), c in eyes.items():
        out[y, x, 0], out[y, x, 1], out[y, x, 2] = c
    return Image.fromarray(out.astype(np.uint8), "RGBA")


# --------------------------------------------------------------------------- #
# Apples
# --------------------------------------------------------------------------- #
def enchanted_apple(img: Image.Image) -> Image.Image:
    """Barely-there retouch: purple stem + two silver rim sparks.

    The apple keeps the exact pixels it had -- only the stem leaves the old
    brown range and moves into the pack's purple, and two rim pixels get a
    silver highlight so the OP gap reads as "special" next to the golden one.
    """
    a = np.array(img.convert("RGBA")).astype(np.uint8)
    h, w = a.shape[:2]
    for y in range(h):
        for x in range(w):
            r, g, b, al = a[y, x]
            if al < 20:
                continue
            if y <= 8 and r > 80 and r < 190 and g < 110 and b < 60:
                # old brown stem -> violet stem, lighter at the tip
                t = (r - 80) / 110.0
                a[y, x, :3] = (int(64 + 46 * t), int(38 + 26 * t), int(104 + 46 * t))
    # two silver sparks on the rim (top-left and lower-right), 1 px each
    for (x, y) in ((5, 13), (22, 21)):
        if a[y, x, 3] > 0:
            a[y, x, :3] = SILVER
    return Image.fromarray(a, "RGBA")


# --------------------------------------------------------------------------- #
# Enchantment glint -- wavy purple ribbons
# --------------------------------------------------------------------------- #
def glint(size: int = 128) -> Image.Image:
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float64)
    two_pi = 2 * np.pi

    def wave(a, b, amp, c, d, phase):
        """Periodic wave that snakes because its phase is itself a wave."""
        phase_mod = amp * np.sin(two_pi * (c * xx + d * yy) / size + phase)
        return np.sin(two_pi * (a * xx + b * yy) / size + phase_mod)

    def ribbon(field, width):
        return np.clip(1.0 - np.abs(field) / width, 0.0, 1.0) ** 0.7

    # five ribbon families, each with its own direction and snake frequency
    layers = [
        (ribbon(wave(2, 1, 1.5, 1, 3, 0.0), 0.20), (150, 96, 226)),
        (ribbon(wave(1, 2, 1.8, 3, 1, 2.0), 0.20), (126, 78, 202)),
        (ribbon(wave(3, 1, 1.2, 2, 4, 4.1), 0.16), (100, 60, 176)),
        (ribbon(wave(1, 3, 2.0, 4, 2, 5.4), 0.16), (176, 128, 244)),
        (ribbon(wave(2, 3, 2.4, 1, 2, 1.3), 0.12), (208, 176, 250)),
    ]
    canvas = np.zeros((size, size, 3), np.float32)
    for mask, colour in layers:
        for c in range(3):
            canvas[..., c] = np.maximum(canvas[..., c],
                                        mask * colour[c] * 0.85)
    rng = np.random.default_rng(1234)

    img = Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8), "RGB")
    img = img.filter(ImageFilter.GaussianBlur(0.7))

    # a few silver sparkles that ride along the ribbons
    arr = np.array(img).astype(np.float32)
    for _ in range(26):
        x, y = int(rng.integers(0, size)), int(rng.integers(0, size))
        if arr[y, x].max() > 60:
            arr[y, x] = (238, 236, 250)
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    return img.convert("RGBA")


# --------------------------------------------------------------------------- #
# End crystal
# --------------------------------------------------------------------------- #
def end_crystal(img: Image.Image) -> Image.Image:
    """Purple crystal with a little more facet contrast, geometry untouched."""
    out = purpleise_image(img, strength=1.0)
    a = np.array(out).astype(np.float32)
    lum = a[..., :3].mean(-1, keepdims=True) / 255.0
    a[..., :3] = np.clip((lum - 0.5) * 1.30 * 255 + 150, 0, 255) * 0.30 + a[..., :3] * 0.70
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
