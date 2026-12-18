#!/usr/bin/env python3
"""GUI, branding and cover art for J7YX 200 Special."""
from __future__ import annotations

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from purple_core import (DEEP, LAVENDER, LILA, PURPLE, ROYAL, SILVER, SILVER_HI,
                         VOID0, VOID1, VOID2, purpleise_image)

UPLOADS = __import__("pathlib").Path("/tmp/arena-coding-uploads")
FONT_DIR = __import__("pathlib").Path("/usr/share/fonts/truetype/dejavu")


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_DIR / name), size)


# --------------------------------------------------------------------------- #
# Branding: the supplied J7YX lettering, slurred into an elegant purple script
# --------------------------------------------------------------------------- #
def _premult_resize(img: Image.Image, size) -> Image.Image:
    """Downscale colour and alpha independently.

    The colour plane is point-sampled (the lettering is a flat violet ramp, so
    there is nothing to average), the alpha plane is filtered -- that gives
    smooth anti-aliased edges without ever dividing by a tiny alpha, which is
    what used to produce coloured speckles on the outline.
    """
    a = np.array(img.convert("RGBA")).astype(np.uint8)
    col = Image.fromarray(a[..., :3], "RGB").resize(size, Image.NEAREST)
    al = Image.fromarray(a[..., 3], "L").resize(size, Image.LANCZOS)
    out = np.dstack([np.array(col), np.array(al)])
    return Image.fromarray(out, "RGBA")


def brand_logo(cap_height: int = 21, shear: float = 0.26,
               gradient=True) -> Image.Image:
    """Return the J7YX wordmark as a purple, gently slanted banner."""
    src = Image.open(UPLOADS / "image-19.png").convert("RGBA")
    a = np.array(src)
    ys, xs = np.where(a[..., 3] > 10)
    src = src.crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))

    # 4x supersample keeps the shear anti-aliased at 16 px
    S = 4
    big = src.resize((src.width * S, src.height * S), Image.NEAREST)
    # re-grade the artwork as a violet template: dark outline -> deep violet,
    # body -> royal purple, highlights -> lavender/silver
    arr = np.array(purpleise_image(big)).astype(np.float32)
    lum = (0.2126 * arr[..., 0] + 0.7152 * arr[..., 1] + 0.0722 * arr[..., 2]) / 255.0
    if gradient:
        RAMP = [(30, 18, 52), (52, 30, 88), (78, 46, 130), (108, 66, 172),
                (142, 94, 208), (178, 136, 238), (214, 188, 250), (246, 242, 255)]
        idx = np.clip((lum * (len(RAMP) - 1) + 0.35).astype(int), 0, len(RAMP) - 1)
        for i, c in enumerate(RAMP):
            m = idx == i
            arr[m, 0], arr[m, 1], arr[m, 2] = c
    # shear: x += shear * (h - y - 1) so the baseline stays put
    h, w = arr.shape[:2]
    shift = (shear * (h - 1 - np.arange(h))).astype(int)
    out = np.zeros((h, w + shift.max() + 1, 4), np.float32)
    for y in range(h):
        out[y, shift[y]:shift[y] + w] = arr[y]
    logo = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")
    target_h = cap_height
    target_w = max(1, round(logo.width * target_h / logo.height))
    logo = _premult_resize(logo, (target_w, target_h))
    # tighten the alpha so 1 px strokes stay crisp after the downscale
    b = np.array(logo).astype(np.float32)
    b[..., 3] = np.clip((b[..., 3] / 255.0) ** 0.78 * 258, 0, 255)
    return Image.fromarray(b.astype(np.uint8), "RGBA")


# --------------------------------------------------------------------------- #
# Inventory sheet
# --------------------------------------------------------------------------- #
INV_RAMP = [(12, 10, 20), (24, 20, 36), (40, 32, 58), (58, 46, 82),
            (76, 62, 106), (96, 80, 130), (128, 110, 168), (172, 152, 212)]


def _ramp_map(lum: np.ndarray, ramp) -> np.ndarray:
    n = len(ramp) - 1
    idx = np.clip((lum * n + 0.5).astype(int), 0, n)
    out = np.zeros(lum.shape + (3,), np.float32)
    for i, c in enumerate(ramp):
        m = idx == i
        out[m] = c
    return out


def inventory_sheet(base: Image.Image, logo: Image.Image,
                    box=(97, 59, 74, 20)) -> Image.Image:
    """Rebuild the inventory sheet in the pack's deep purple palette."""
    a = np.array(base.convert("RGBA")).astype(np.float32)
    lum = (0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]) / 255.0
    rgb = _ramp_map(lum, INV_RAMP)
    arr = np.concatenate([rgb, a[..., 3:4]], -1)

    x0, y0, bw, bh = box
    # remove the old A7YZ lettering without flattening the panel: every row of
    # the band is filled by interpolating the untouched pixels left and right
    left, right = x0 - 4, x0 + bw + 3
    for y in range(y0 - 2, y0 + bh + 2):
        c_l = arr[y, left]
        c_r = arr[y, right]
        for x in range(left + 1, right):
            t = (x - left) / (right - left)
            arr[y, x, :3] = c_l[:3] * (1 - t) + c_r[:3] * t

    # a discreet purple shimmer: soft light from the upper left, nothing more
    h, w = arr.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.sqrt(((xx - w * 0.30) / w) ** 2 + ((yy - h * 0.22) / h) ** 2)
    glow = np.clip(1.0 - r * 1.9, 0, 1) ** 1.8
    arr[..., :3] = np.clip(arr[..., :3] + glow[..., None] * np.array([58, 34, 96], np.float32), 0, 255)

    sheet = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")
    sheet.alpha_composite(logo, dest=(x0 + (bw - logo.width) // 2,
                                      y0 + bh - logo.height))
    return sheet


# --------------------------------------------------------------------------- #
# pack.png cover
# --------------------------------------------------------------------------- #
def pack_cover(logo: Image.Image, size: int = 512) -> Image.Image:
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    t = yy / size
    bg = (np.array(VOID0, np.float32) * (1 - t[..., None])
          + np.array(VOID2, np.float32) * t[..., None])
    # radial glow behind the wordmark
    cx, cy = size * 0.5, size * 0.42
    r = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / (size * 0.62)
    glow = np.clip(1 - r, 0, 1) ** 2.2
    bg = bg + glow[..., None] * np.array([96, 52, 170], np.float32) * 0.85
    # faint void stars
    rng = np.random.default_rng(7)
    for _ in range(140):
        x, y = int(rng.integers(0, size)), int(rng.integers(0, size))
        v = 90 + 120 * rng.random()
        bg[y, x] = np.clip(bg[y, x] + v * 0.45, 0, 255)
    img = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8), "RGB").convert("RGBA")

    # wordmark
    big = logo.resize((int(logo.width * 5.0), int(logo.height * 5.0)), Image.LANCZOS)
    img.alpha_composite(big, dest=((size - big.width) // 2, int(size * 0.235)))
    d = ImageDraw.Draw(img)
    text = "2 0 0   S P E C I A L"
    sub = font("DejaVuSans-Bold.ttf", 54)
    while d.textlength(text, font=sub) > size - 70 and sub.size > 20:
        sub = font("DejaVuSans-Bold.ttf", sub.size - 2)
    tw = d.textlength(text, font=sub)
    d.text(((size - tw) / 2, size * 0.235 + big.height + 24), text,
           font=sub, fill=(216, 198, 252, 255))
    low = font("DejaVuSans.ttf", 26)
    tail = "PURPLE VOID  \u00b7  CLEAN PVP"
    tw2 = d.textlength(tail, font=low)
    d.text(((size - tw2) / 2, size * 0.80), tail, font=low, fill=(150, 130, 190, 255))
    # thin silver frame
    d.rectangle([16, 16, size - 17, size - 17], outline=(150, 132, 196, 255))
    d.rectangle([19, 19, size - 20, size - 20], outline=(70, 52, 108, 255))
    return img


# --------------------------------------------------------------------------- #
# Title screen overlay -- "Home Sweet Home"
# --------------------------------------------------------------------------- #
def home_overlay(art: Image.Image, size=(1344, 756)) -> Image.Image:
    img = art.convert("RGB").resize(size, Image.LANCZOS).convert("RGBA")
    # unify the colour story: a violet wash + vignette
    arr = np.array(img).astype(np.float32)
    wash = np.array([92, 48, 160], np.float32)
    arr[..., :3] = np.clip(arr[..., :3] * 0.82 + wash * 0.30, 0, 255)
    w, h = size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    vig = 1.0 - 0.55 * (((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    arr[..., :3] *= np.clip(vig, 0.35, 1.0)[..., None]
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")

    d = ImageDraw.Draw(img)
    title = font("DejaVuSerif.ttf", 86)
    text = "Home Sweet Home"
    tw = d.textlength(text, font=title)
    y = h * 0.68
    d.text(((w - tw) / 2 + 2, y + 3), text, font=title, fill=(20, 12, 34, 200))
    d.text(((w - tw) / 2, y), text, font=title, fill=(232, 218, 252, 255))
    small = font("DejaVuSans.ttf", 30)
    sub = "J7YX 200 SPECIAL"
    sw = d.textlength(sub, font=small)
    d.text(((w - sw) / 2, y + 104), sub, font=small, fill=(178, 150, 226, 255))
    # hairline under the title
    d.line([(w / 2 - tw / 2, y + 86), (w / 2 + tw / 2, y + 86)],
           fill=(150, 120, 210, 160), width=2)
    return img
