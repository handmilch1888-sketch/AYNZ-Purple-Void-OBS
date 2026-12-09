#!/usr/bin/env python3
"""
J7YX 100 Follower Pack -- build script (v2)
Minecraft Java Edition 1.21.11 resource pack generator.

v1 (inventory GUI + Totem) is preserved verbatim in behaviour; v2 adds the
remaining features of the project brief:

  * sharper A7YZ lettering inside the inventory            (premultiplied downscale)
  * sharper, supersampled main-menu background
  * professional pack description incl. "Made by PARZ1VAL"
  * Low Fire / Low Shield / Small Totem Pop
  * weapons, tools, mace, trident, consumables
  * cleaned stone / deepslate / cobblestone / dirt, obsidian, bedrock, glass
  * icy End Crystal entity texture (held item stays Vanilla)
  * white + icy-blue enchantment glint (item and armor)
  * cleaner cobweb
  * subtle hit particles, reduced explosion particles
  * refined clouds

Run:  python3 build_pack.py
"""

import json
import shutil
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

# --------------------------------------------------------------------------- #
# Paths
# --------------------------------------------------------------------------- #
VANILLA = Path("/tmp/vanilla-1.21.11/assets/minecraft")
UPLOADS = Path("/tmp/arena-coding-uploads")
REPO = Path("/home/user/AYNZ-Purple-Void-OBS")
STAGE = REPO / "J7YX_100_Follower_Pack_1.21.11"
ZIP_PATH = REPO / "J7YX_100_Follower_Pack_1.21.11.zip"
PREVIEW = Path("/tmp/pack_preview")
PREVIEW.mkdir(parents=True, exist_ok=True)

TEX = Path("assets/minecraft/textures")
RESTORE = REPO / "restore/v3"
# Phase 5: these were rolled back to the v3 files verbatim (byte-for-byte).
RESTORED_V3 = {
    "obsidian.png": "assets/minecraft/textures/block/obsidian.png",
    "inventory.png": "assets/minecraft/textures/gui/container/inventory.png",
    "mace.png": "assets/minecraft/textures/item/mace.png",
    "wind_charge.png": "assets/minecraft/textures/item/wind_charge.png",
    "netherite_axe.png": "assets/minecraft/textures/item/netherite_axe.png",
    "netherite_hoe.png": "assets/minecraft/textures/item/netherite_hoe.png",
    "netherite_pickaxe.png": "assets/minecraft/textures/item/netherite_pickaxe.png",
    "netherite_shovel.png": "assets/minecraft/textures/item/netherite_shovel.png",
    "netherite_sword.png": "assets/minecraft/textures/item/netherite_sword.png",
}
MDL = Path("assets/minecraft/models")

# --------------------------------------------------------------------------- #
# Icy-blue palette (sampled from image-4.png)
# --------------------------------------------------------------------------- #
ANCHORS = [
    (0,   (14, 18, 24)),     # outer border            #0e1218
    (55,  (74, 98, 122)),    # slot top/left border    #4a627a
    (85,  (83, 106, 128)),   # shadow bevel            #536a80
    (139, (134, 161, 182)),  # slot interior / arrow   #86a1b6
    (198, (180, 202, 222)),  # main panel fill         #b4cade
    (255, (214, 232, 248)),  # bevel highlight         #d6e8f8
]
PLAYER_BOX = (51, 67, 82)     # dark slate player preview box
SLOT_OUTLINE = (57, 85, 107)  # empty armor/offhand outline


def build_lut():
    xs = np.array([a[0] for a in ANCHORS], dtype=float)
    lut = np.zeros((256, 3), dtype=np.uint8)
    for ch in range(3):
        ys = np.array([a[1][ch] for a in ANCHORS], dtype=float)
        lut[:, ch] = np.interp(np.arange(256), xs, ys).astype(np.uint8)
    return lut


LUT = build_lut()

# --------------------------------------------------------------------------- #
# Generic helpers
# --------------------------------------------------------------------------- #


def load(rel):
    """Load a vanilla texture as RGBA."""
    return Image.open(VANILLA / rel).convert("RGBA")


def save_img(img, dst):
    dst = Path(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    img.save(dst)


def save_bytes(data, dst):
    dst = Path(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(data)


def remap_greys(img):
    """Recolour pure-grey pixels through the icy-blue LUT, keep the rest."""
    arr = np.array(img.convert("RGBA"))
    r, g, b, a = arr[..., 0], arr[..., 1], arr[..., 2], arr[..., 3]
    grey = (r == g) & (g == b) & (a > 0)
    if grey.any():
        idx = r[grey].astype(np.intp)
        arr[grey, 0] = LUT[idx, 0]
        arr[grey, 1] = LUT[idx, 1]
        arr[grey, 2] = LUT[idx, 2]
    return Image.fromarray(arr, "RGBA")


def copy_with_mcmeta(src, dst):
    dst = Path(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    mc = Path(src).with_suffix(".png.mcmeta")
    if mc.exists():
        shutil.copy2(mc, dst.with_suffix(".png.mcmeta"))


def copy_mcmeta(src, dst):
    """Copy ONLY the sibling .png.mcmeta (never the texture itself)."""
    mc = Path(src).with_suffix(".png.mcmeta")
    if mc.exists():
        d = Path(dst).with_suffix(".png.mcmeta")
        d.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(mc, d)


def save_remap(src, dst):
    save_img(remap_greys(Image.open(src)), dst)
    mc = Path(src).with_suffix(".png.mcmeta")
    if mc.exists():
        Path(dst).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(mc, Path(dst).with_suffix(".png.mcmeta"))


def resize_premult(img, size, resample=Image.Resampling.LANCZOS):
    """Resize in premultiplied-alpha space to avoid dark/coloured edge fringes."""
    arr = np.asarray(img.convert("RGBA")).astype(np.float32)
    a = arr[..., 3] / 255.0
    chans = []
    for i in range(3):
        f = Image.fromarray(arr[..., i] * a, mode="F").resize(size, resample)
        chans.append(np.asarray(f))
    al = np.asarray(Image.fromarray(arr[..., 3], mode="F").resize(size, resample))
    safe = np.maximum(al / 255.0, 1e-6)
    rgb = np.stack([c / safe for c in chans], axis=-1)
    return Image.fromarray(
        np.clip(np.dstack([rgb, al]), 0, 255).astype(np.uint8), "RGBA"
    )


def unsharp_rgba(img, radius=1.0, percent=120, threshold=1):
    """Unsharp-mask the colour channels, leave alpha untouched."""
    rgba = img.convert("RGBA")
    rgb = rgba.convert("RGB").filter(
        ImageFilter.UnsharpMask(radius=radius, percent=percent, threshold=threshold)
    )
    return Image.merge("RGBA", (*rgb.split(), rgba.getchannel("A")))


def hue_rotate(img, degrees, sat_min=0.12, keep_alpha=True):
    """Rotate hue of saturated pixels (HSV)."""
    rgba = img.convert("RGBA")
    hsv = np.array(rgba.convert("RGB").convert("HSV")).astype(np.float32)
    rgb = np.array(rgba.convert("RGB")).astype(np.float32)
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1)
    mask = sat > sat_min
    hsv[..., 0][mask] = (hsv[..., 0][mask] + degrees * 255.0 / 360.0) % 256
    out = Image.fromarray(hsv.astype(np.uint8), "HSV").convert("RGB")
    res = Image.merge("RGBA", (*out.split(), rgba.getchannel("A")))
    return res


def force_hue(img, target_deg, sat_min=0.12, sat_scale=0.85):
    """Set the hue of saturated pixels to a fixed value (keeps V and shape)."""
    rgba = img.convert("RGBA")
    hsv = np.array(rgba.convert("RGB").convert("HSV")).astype(np.float32)
    rgb = np.array(rgba.convert("RGB")).astype(np.float32)
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1)
    mask = sat > sat_min
    hsv[..., 0][mask] = target_deg * 255.0 / 360.0
    hsv[..., 1][mask] = np.clip(hsv[..., 1][mask] * sat_scale, 0, 255)
    out = Image.fromarray(hsv.astype(np.uint8), "HSV").convert("RGB")
    return Image.merge("RGBA", (*out.split(), rgba.getchannel("A")))


def quantize_levels(img, levels, median=3, alpha_from=None):
    """Median-filter then snap every pixel to the nearest given colour."""
    src = img.convert("RGBA")
    med = src.convert("RGB") if not median else \
        src.convert("RGB").filter(ImageFilter.MedianFilter(median))
    arr = np.array(med).astype(np.float32)
    lv = np.array(levels, dtype=np.float32)
    d = ((arr[..., None, :] - lv[None, None, :, :]) ** 2).sum(-1)
    out = lv[d.argmin(-1)].astype(np.uint8)
    alpha = np.array(src.getchannel("A"))
    return Image.fromarray(np.dstack([out, alpha]), "RGBA")


def cool_metals(img, amount=0.10, tint=(214, 232, 248), lum_min=110, sat_max=0.35):
    """Nudge light, desaturated (metal) pixels toward icy white/silver."""
    arr = np.array(img.convert("RGBA")).astype(np.float32)
    rgb = arr[..., :3]
    mx, mn = rgb.max(-1), rgb.min(-1)
    lum = rgb.mean(-1)
    sat = (mx - mn) / np.maximum(mx, 1)
    mask = (arr[..., 3] > 0) & (sat < sat_max) & (lum > lum_min)
    t = np.array(tint, dtype=np.float32)
    rgb[mask] = rgb[mask] * (1 - amount) + t * amount
    return Image.fromarray(np.clip(np.dstack([rgb, arr[..., 3]]), 0, 255).astype(np.uint8), "RGBA")


def scale_alpha(img, factor):
    arr = np.array(img.convert("RGBA")).astype(np.float32)
    arr[..., 3] = np.clip(arr[..., 3] * factor, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


# --------------------------------------------------------------------------- #
# Authored block textures (Phase 4)
# --------------------------------------------------------------------------- #
# The v1-v3 blocks were re-quantised Vanilla textures. That keeps Vanilla's
# pixel noise, which is exactly what Phase 4 asks to remove. These helpers
# produce *authored* 16x16 tiles instead: a periodic value-noise field is
# quantised into a small, fixed palette and then de-speckled, so every pixel
# belongs to a patch (no isolated noise pixels) and the tile repeats cleanly.
def _periodic_field(size, cells, rng):
    """Bilinear value noise on a `cells` lattice that wraps in both axes."""
    lat = rng.random((cells, cells)).astype(np.float32)
    t = np.arange(size, dtype=np.float32) * cells / size
    i0 = np.floor(t).astype(int) % cells
    i1 = (i0 + 1) % cells
    f = t - np.floor(t)
    f = f * f * (3 - 2 * f)                      # smoothstep
    fy = f[:, None]
    fx = f[None, :]
    a = lat[i0][:, i0]
    b = lat[i0][:, i1]
    c = lat[i1][:, i0]
    d = lat[i1][:, i1]
    top = a * (1 - fx) + b * fx
    bot = c * (1 - fx) + d * fx
    return top * (1 - fy) + bot * fy


def noise16(seed, cells, octaves=2, persistence=0.42):
    rng = np.random.default_rng(seed)
    acc = np.zeros((16, 16), np.float32)
    amp, norm = 1.0, 0.0
    for i in range(octaves):
        acc += amp * _periodic_field(16, cells * (2 ** i), rng)
        norm += amp
        amp *= persistence
    acc /= norm
    return (acc - acc.min()) / max(float(acc.max() - acc.min()), 1e-6)


def despeckle(idx, passes=2):
    """Replace pixels that have no orthogonal neighbour of their own level.

    This is what guarantees 'no random pixels': a lone level change is folded
    into its surroundings, while real patch edges (>= 2 px wide) survive.
    """
    idx = idx.copy()
    for _ in range(passes):
        p = np.pad(idx, 1, mode="wrap")
        nb = np.stack([p[0:16, 1:17], p[2:18, 1:17], p[1:17, 0:16], p[1:17, 2:18]])
        lonely = (nb == idx[None]).sum(0) == 0
        if lonely.any():
            med = np.median(nb, axis=0)
            idx = np.where(lonely, med.astype(idx.dtype), idx)
    return idx


def majority_smooth(idx, passes=1):
    """3x3 median filter on the level map -- turns speckle into solid patches."""
    for _ in range(passes):
        p = np.pad(idx, 1, mode="wrap")
        win = np.stack([p[y:y + 16, x:x + 16]
                        for y in range(3) for x in range(3)])
        idx = np.median(win, axis=0).astype(idx.dtype)
    return idx


def level_index(field, cuts):
    """Map a 0..1 field to 0..len(cuts) using explicit quantile cuts."""
    idx = np.zeros(field.shape, np.int16)
    for cut in cuts:
        idx += (field >= np.quantile(field, cut)).astype(np.int16)
    return idx


def render_levels(idx, palette, alpha=None):
    arr = np.array(palette, dtype=np.uint8)[np.clip(idx, 0, len(palette) - 1)]
    a = np.full(idx.shape + (1,), 255, np.uint8) if alpha is None else \
        np.clip(np.asarray(alpha), 0, 255).astype(np.uint8)[..., None]
    return Image.fromarray(np.concatenate([arr, a], axis=-1), "RGBA")


def authored_block(seed, palette, cuts, cells=4, octaves=2):
    field = noise16(seed, cells, octaves)
    idx = despeckle(level_index(field, cuts))
    return render_levels(idx, palette)


# --------------------------------------------------------------------------- #
# A7YZ logo (quality pass)
# --------------------------------------------------------------------------- #
LOGO_SIZE = (72, 21)     # Phase 4: wider so the letters get real gaps
LOGO_POS = (98, 59)      # keeps the A7YZ block centred, right edge still inside
LOGO_LETTER_GAP = 8      # extra gap between glyphs at source resolution


def extract_logo(target_w=LOGO_SIZE[0], target_h=LOGO_SIZE[1]):
    """Alpha-matte the A7YZ lettering from the reference, downscale correctly.

    v1 downscaled straight (non-premultiplied) RGBA, which bleeds the colour
    of fully transparent pixels into the edges and produces dirty fringes.
    v2 premultiplies first, resizes each channel, unpremultiplies, then
    sharpens -- no fringing, much cleaner letterforms.

    Phase 4: the four glyphs are now cut apart at the three column minima of
    the alpha profile and re-assembled with LOGO_LETTER_GAP extra pixels
    between them (wider canvas, same glyph size) -> the letter spacing grows
    while design, style and colours stay untouched.
    """
    im4 = Image.open(UPLOADS / "image-4.png").convert("RGB")
    crop = im4.crop((700, 270, 1002, 372))          # lettering only
    arr = np.array(crop).astype(np.float64)

    border = np.concatenate([arr[0, :, :], arr[-1, :, :], arr[:, 0, :], arr[:, -1, :]])
    bg = np.median(border, axis=0)

    dist = np.sqrt(((arr - bg) ** 2).sum(axis=2))
    alpha = np.clip((dist - 12.0) / 40.0, 0.0, 1.0)
    rgb = np.where(
        alpha[..., None] > 1e-6,
        (arr - bg * (1.0 - alpha[..., None])) / np.maximum(alpha[..., None], 1e-6),
        0.0,
    )
    logo = Image.fromarray(
        np.dstack([np.clip(rgb, 0, 255), alpha * 255.0]).astype(np.uint8), "RGBA"
    )

    bbox = logo.getchannel("A").getbbox()
    if bbox:
        logo = logo.crop(bbox)

    # --- cut the glyphs apart at the three profile minima ----------------- #
    prof = np.array(logo.getchannel("A")).astype(np.float64).sum(0)
    w = logo.width
    cuts = []
    for lo, hi in ((0.36, 0.46), (0.56, 0.66), (0.80, 0.88)):
        a, b = int(w * lo), int(w * hi)
        cuts.append(a + int(np.argmin(prof[a:b])))
    bounds = [0] + cuts + [w]
    pieces = [logo.crop((bounds[k], 0, bounds[k + 1], logo.height))
              for k in range(len(bounds) - 1)]
    total = sum(p.width for p in pieces) + LOGO_LETTER_GAP * (len(pieces) - 1)
    spaced = Image.new("RGBA", (total, logo.height), (0, 0, 0, 0))
    x = 0
    for p in pieces:
        spaced.alpha_composite(p, (x, 0))
        x += p.width + LOGO_LETTER_GAP
    logo = spaced

    logo = resize_premult(logo, (target_w, target_h))

    a = np.array(logo).astype(np.float64)
    a[..., 3] = np.clip((a[..., 3] / 255.0) ** 0.62 * 255.0, 0, 255)
    a[..., :3] = np.clip(a[..., :3] * 1.05, 0, 255)
    logo = Image.fromarray(a.astype(np.uint8), "RGBA")

    # Crisp the 1-2 px strokes: sharpen colour, then tighten the alpha edge.
    logo = unsharp_rgba(logo, radius=0.8, percent=160, threshold=0)
    al = Image.fromarray(np.array(logo.getchannel("A")), mode="L").filter(
        ImageFilter.UnsharpMask(radius=0.8, percent=200, threshold=0)
    )
    return Image.merge("RGBA", (*logo.convert("RGB").split(), al))


# --------------------------------------------------------------------------- #
# Inventory sheet
# --------------------------------------------------------------------------- #
def build_inventory():
    img = load("textures/gui/container/inventory.png")
    arr = np.array(img)

    # Vanilla player-preview interior is pure black -> dark slate.
    box = arr[8:78, 26:77]
    black = (box[..., 0] == 0) & (box[..., 1] == 0) & (box[..., 2] == 0)
    box[black, 0], box[black, 1], box[black, 2] = PLAYER_BOX
    arr[8:78, 26:77] = box

    img = remap_greys(Image.fromarray(arr, "RGBA"))
    img.alpha_composite(extract_logo(), dest=LOGO_POS)
    return img


# --------------------------------------------------------------------------- #
# Totem of Undying
# --------------------------------------------------------------------------- #
def build_totem():
    img = load("textures/item/totem_of_undying.png")
    px = img.load()
    light, medium, dark = (165, 220, 255, 255), (74, 168, 232, 255), (33, 112, 192, 255)
    for x0 in (5, 9):
        px[x0, 5] = light
        px[x0 + 1, 5] = medium
        px[x0, 6] = medium
        px[x0 + 1, 6] = dark
    return img


# --------------------------------------------------------------------------- #
# Blocks
# --------------------------------------------------------------------------- #
STONE_LEVELS = [(117, 117, 117), (127, 127, 127), (138, 138, 138)]
STONE_BRICK_LEVELS = [(112, 112, 112), (122, 122, 122), (132, 132, 132), (141, 141, 141)]
COBBLE_LEVELS = [(96, 96, 96), (109, 109, 109), (123, 123, 123), (138, 138, 138), (154, 154, 154)]
DEEPSLATE_LEVELS = [(46, 46, 52), (58, 58, 65), (72, 72, 80)]
DEEPSLATE_BRICK_LEVELS = [(48, 48, 54), (56, 56, 62), (64, 64, 71), (72, 72, 80)]
DIRT_LEVELS = [(86, 62, 45), (101, 73, 52), (116, 84, 60), (130, 95, 68), (145, 107, 77)]

# Phase 4 authored palettes (all centred on the Vanilla block's own average so
# the rest of each block family still matches).
# Phase 7: stone is now a near-flat slab.  One base tone plus two steps so
# small that they only register as faint grain -- no blobs, no white, no
# repeating pattern.
STONE_AUTHOR = [(144, 144, 144), (147, 147, 147), (150, 150, 150)]
DEEPSLATE_AUTHOR = [(54, 54, 60), (60, 60, 67), (66, 66, 74)]
DIRT_AUTHOR = [(112, 80, 56), (118, 86, 61), (124, 92, 67)]
GRASS_TOP_AUTHOR = [(133, 133, 133), (144, 144, 144), (156, 156, 156)]
GRASS_SIDE_GREEN = [(103, 167, 61), (117, 181, 75), (130, 193, 87)]
GRASS_OVERLAY_GREY = [(134, 134, 134), (144, 144, 144), (155, 155, 155)]
GLOWSTONE_AUTHOR = [(46, 90, 126), (66, 130, 172), (100, 176, 212), (152, 210, 238)]
OBSIDIAN_AUTHOR = [(12, 8, 20), (25, 17, 38), (31, 68, 95), (72, 152, 196), (104, 176, 216)]
# Vanilla grass side: how many rows of each column are grass (also the shape of
# grass_block_side_overlay, which must stay identical or the tint misaligns).
GRASS_SIDE_DEPTH = [3, 2, 3, 3, 4, 1, 3, 2, 4, 3, 4, 3, 2, 3, 3, 2]



# Glowstone: nine luminous lumps on a jittered 3x3 lattice, evaluated with a
# toroidal (wrapping) distance so the tile repeats seamlessly.  Concentric
# steps around each lump -> dark crevices, a medium body and tight highlights,
# which is structured by construction instead of being noise.
# (cx, cy, weight, peak level)
# Glowstone is a literal 16 x 16 transcription of the supplied reference
# (image-8: 823 px art on a 16-cell grid, 51.4 px per cell).  Sampled at every
# cell centre, then snapped to the seven blues the reference actually uses.
GLOW_PAL = [(20, 28, 46), (32, 49, 75), (46, 81, 118), (70, 119, 159),
            (137, 201, 236), (186, 227, 251), (232, 246, 254)]
GLOW_ART = [
    "4323234331065313",
    "5433311312355434",
    "1312100132114310",
    "0003431236421123",
    "2036553245532254",
    "3245544234313564",
    "3213443211123341",
    "4231131331432113",
    "5432310236541046",
    "5331543235523214",
    "3113431013413201",
    "1001114521000110",
    "0143125643125431",
    "2465531431046531",
    "2354332110213112",
    "3143125400101003",
]


def build_glowstone_texture():
    img = np.zeros((16, 16, 3), np.uint8)
    for y, row in enumerate(GLOW_ART):
        for x, ch in enumerate(row):
            img[y, x] = GLOW_PAL[int(ch)]
    return Image.fromarray(img, "RGB")


def build_stone_texture():
    """Near-uniform grey stone: a flat base with isolated, single-pixel grain.

    Phase 7 asked for a truly clean stone instead of a recoloured Vanilla
    texture, so the field is flattened: every pixel sits on the base tone
    unless the hash puts a single, unconnected step one shade above or below.
    """
    dark, base, light = (0, 1, 2)
    idx = np.full((16, 16), base, np.int8)
    h = noise16(0x5701, 16, 1)
    for y in range(16):
        for x in range(16):
            v = h[y, x]
            if v > 0.90:
                idx[y, x] = light
            elif v < 0.15:
                idx[y, x] = dark
    # keep every step isolated: no two neighbours share a non-base tone
    for y in range(16):
        for x in range(16):
            if idx[y, x] == base:
                continue
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ny, nx = y + dy, x + dx
                if 0 <= ny < 16 and 0 <= nx < 16 and idx[ny, nx] == idx[y, x]:
                    if (ny, nx) > (y, x):
                        idx[ny, nx] = base
    return render_levels(idx, STONE_AUTHOR)


def build_deepslate_top():
    """Top/bottom face of deepslate: the same palette as the sides, arranged as
    the soft concentric ring Vanilla uses so the block still reads as a column."""
    ring = np.zeros((16, 16), np.float32)
    for y in range(16):
        for x in range(16):
            ring[y, x] = np.hypot(x - 7.5, y - 7.5) / 8.0
    field = 0.30 * ring + 0.70 * noise16(0x7C31, 12, 1)
    idx = level_index(field, (0.38, 0.68))
    return render_levels(despeckle(idx, passes=1), DEEPSLATE_AUTHOR)


def build_blocks():
    """Cleaned Vanilla-inspired block textures."""
    out = TEX / "block"

    # --- stone ---------------------------------------------------------- #
    # Authored, not re-quantised: near-uniform grey, three subtle steps and
    # zero isolated pixels (Phase 4, item 18).
    save_img(build_stone_texture(), STAGE / out / "stone.png")
    smooth = quantize_levels(load("textures/block/smooth_stone.png"),
                             [(120, 120, 120), (126, 126, 126), (132, 132, 132)])
    save_img(smooth, STAGE / out / "smooth_stone.png")

    # --- cobblestone + stone family ------------------------------------- #
    save_img(quantize_levels(load("textures/block/cobblestone.png"), COBBLE_LEVELS),
             STAGE / out / "cobblestone.png")
    save_img(quantize_levels(load("textures/block/mossy_cobblestone.png"),
                             [(78, 96, 70), (96, 96, 96), (110, 110, 110),
                              (124, 124, 124), (140, 140, 140)]),
             STAGE / out / "mossy_cobblestone.png")
    for name, lv in (
        ("stone_bricks", STONE_BRICK_LEVELS),
        ("cracked_stone_bricks", STONE_BRICK_LEVELS),
        ("mossy_stone_bricks",
         [(88, 104, 82), (104, 104, 104), (118, 118, 118), (131, 131, 131)]),
        ("chiseled_stone_bricks", STONE_BRICK_LEVELS),
    ):
        save_img(quantize_levels(load(f"textures/block/{name}.png"), lv),
                 STAGE / out / f"{name}.png")

    # --- deepslate family ----------------------------------------------- #
    # Vanilla's deepslate model is a cube_column: `deepslate` on the four side
    # faces and `deepslate_top` on the top and bottom.  Both must be authored,
    # otherwise top/bottom silently stay Vanilla.
    save_img(authored_block(0x3D5A, DEEPSLATE_AUTHOR, (0.38, 0.68), cells=12, octaves=1),
             STAGE / out / "deepslate.png")
    save_img(build_deepslate_top(), STAGE / out / "deepslate_top.png")
    for name, lv in (
        ("cobbled_deepslate", DEEPSLATE_BRICK_LEVELS),
        ("polished_deepslate", DEEPSLATE_LEVELS),
        ("deepslate_bricks", DEEPSLATE_BRICK_LEVELS),
        ("cracked_deepslate_bricks", DEEPSLATE_BRICK_LEVELS),
        ("deepslate_tiles", DEEPSLATE_BRICK_LEVELS),
        ("cracked_deepslate_tiles", DEEPSLATE_BRICK_LEVELS),
        ("chiseled_deepslate", DEEPSLATE_LEVELS),
    ):
        p = VANILLA / f"textures/block/{name}.png"
        if p.exists():
            save_img(quantize_levels(load(f"textures/block/{name}.png"), lv),
                     STAGE / out / f"{name}.png")

    # --- dirt ----------------------------------------------------------- #
    dirt_idx = despeckle(level_index(noise16(0xD127, 3, 1), (0.36, 0.76)))
    dirt_img = render_levels(dirt_idx, DIRT_AUTHOR)
    save_img(dirt_img, STAGE / out / "dirt.png")
    save_img(quantize_levels(load("textures/block/coarse_dirt.png"),
                             [(104, 74, 52), (114, 82, 58), (124, 90, 64), (134, 99, 71)]),
             STAGE / out / "coarse_dirt.png")

    # --- grass block ----------------------------------------------------- #
    # grass_block_top  : greyscale (Vanilla tints it per biome) -> clean green
    # grass_block_side : authored dirt + baked green fringe
    # ..._side_overlay : same fringe shape in greyscale, tinted on top
    save_img(authored_block(0x6A55, GRASS_TOP_AUTHOR, (0.30, 0.80), cells=3),
             STAGE / out / "grass_block_top.png")

    green_field = noise16(0x6A56, 3, 2)
    gidx = despeckle(level_index(green_field, (0.42,)))
    side = np.array(dirt_img).copy()
    overlay = np.zeros((16, 16, 4), np.uint8)
    for x, depth in enumerate(GRASS_SIDE_DEPTH):
        for y in range(depth):
            lvl = gidx[y, x] + 1            # 1..2: never the darkest step
            side[y, x, :3] = GRASS_SIDE_GREEN[min(lvl, 2)]
            grey = GRASS_OVERLAY_GREY[min(lvl, 2)]
            overlay[y, x] = (grey[0], grey[1], grey[2], 255)
    save_img(Image.fromarray(side, "RGBA"), STAGE / out / "grass_block_side.png")
    save_img(Image.fromarray(overlay, "RGBA"), STAGE / out / "grass_block_side_overlay.png")

    # --- glowstone: authored ice-blue, four luminous steps ---------------- #
    save_img(build_glowstone_texture(), STAGE / out / "glowstone.png")

    # --- obsidian: rolled back to the v3 file (see stage()) --------------- #

    # --- bedrock: dark grey + navy details ------------------------------ #
    a = np.array(load("textures/block/bedrock.png")).astype(np.float32)
    lum = a[..., :3].mean(-1)
    lo, hi = np.percentile(lum, 5), np.percentile(lum, 99)
    t = np.clip((lum - lo) / max(hi - lo, 1), 0, 1)
    g = 38 + t * 34                       # dark grey ramp
    navy = np.clip((t - 0.55) / 0.45, 0, 1) * 26
    a[..., 0] = g
    a[..., 1] = g + navy * 0.55
    a[..., 2] = g + navy
    save_img(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA"),
             STAGE / out / "bedrock.png")

    # --- glass: keep transparency, icy-white frame ---------------------- #
    g = np.array(load("textures/block/glass.png"))
    m = g[..., 3] > 0
    rgb = g[..., :3].astype(np.float32)
    rgb[m] = np.clip(rgb[m] * 0.68 + np.array([196, 222, 240], dtype=np.float32) * 0.32, 0, 255)
    g[..., :3] = rgb
    save_img(Image.fromarray(g, "RGBA"), STAGE / out / "glass.png")
    copy_mcmeta(VANILLA / "textures/block/glass.png", STAGE / out / "glass.png")

    # --- cobweb: cleaner, white + icy-blue, same silhouette ------------- #
    cw = np.array(load("textures/block/cobweb.png")).astype(np.float32)
    lum = cw[..., :3].mean(-1)
    lo, hi = lum[cw[..., 3] > 0].min(), lum[cw[..., 3] > 0].max()
    t = np.clip((lum - lo) / max(hi - lo, 1), 0, 1)
    cold = np.array([150, 190, 222], dtype=np.float32)
    warm = np.array([255, 255, 255], dtype=np.float32)
    cw[..., :3] = cold + (warm - cold) * (t[..., None] ** 0.7)
    save_img(Image.fromarray(np.clip(cw, 0, 255).astype(np.uint8), "RGBA"),
             STAGE / out / "cobweb.png")


# --------------------------------------------------------------------------- #
# Weapons, tools, consumables
# --------------------------------------------------------------------------- #
TIERS = ["wooden", "stone", "copper", "iron", "golden", "diamond", "netherite"]
KINDS = ["sword", "axe", "pickaxe", "shovel", "hoe"]


def despeckle_masked(idx, mask, passes=2):
    """Same idea as despeckle(), but for non-tiling item textures."""
    idx = idx.copy()
    for _ in range(passes):
        p = np.pad(idx, 1, mode="edge")
        nb = np.stack([p[0:-2, 1:-1], p[2:, 1:-1], p[1:-1, 0:-2], p[1:-1, 2:]])
        lonely = ((nb == idx[None]).sum(0) == 0) & mask
        if lonely.any():
            med = np.median(nb, axis=0).astype(idx.dtype)
            idx = np.where(lonely, med, idx)
    return idx


def stepped_palette(img, palette, cuts, median=3, despeckle_passes=2):
    """Median-filter an item, then snap it onto a fixed, clearly stepped ramp.

    This is what removes the pixel noise from the Vanilla metals (Phase 4,
    items 6 and 10) while keeping the exact silhouette.
    """
    src = img.convert("RGBA")
    med = src.convert("RGB") if not median else \
        src.convert("RGB").filter(ImageFilter.MedianFilter(median))
    arr = np.array(med).astype(np.float32)
    alpha = np.array(src.getchannel("A"))
    lum = 0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]
    opaque = alpha > 0
    idx = np.zeros(lum.shape, np.int16)
    if opaque.any():
        for cut in cuts:
            idx += (lum >= np.quantile(lum[opaque], cut)).astype(np.int16)
        idx = despeckle_masked(idx, opaque, passes=despeckle_passes)
    return render_levels(idx, palette, alpha=alpha)


NETHERITE_PALETTE = [(20, 19, 25), (31, 30, 39), (44, 44, 56),
                     (60, 61, 74), (84, 87, 105), (124, 132, 156)]
MACE_PALETTE = [(26, 26, 34), (40, 40, 52), (56, 58, 72),
                (78, 82, 98), (108, 116, 138), (150, 160, 184)]
ELYTRA_PALETTE = [(150, 168, 190), (190, 204, 218), (224, 234, 244), (250, 253, 255)]
WIND_PALETTE = [(56, 96, 132), (84, 140, 180), (120, 180, 216),
                (164, 214, 240), (214, 240, 252)]
NETHERITE_ITEMS = [
    "axe", "boots", "chestplate", "helmet", "hoe", "horse_armor", "ingot",
    "leggings", "nautilus_armor", "pickaxe", "scrap", "shovel", "spear",
    "spear_in_hand", "sword", "upgrade_smithing_template",
]



# --------------------------------------------------------------------------- #
# Golden apple + enchanted golden apple (Bild 2 / Bild 3)
# --------------------------------------------------------------------------- #
# The references are 1024 px illustrations on a 40-cell art grid, so they are
# first reduced to their true 16 x 16 silhouette (area coverage of every 2.5 x
# 2.5 cell block) and then shaded by hand in seven gold steps.  Nothing is
# generated randomly: every pixel below is deliberate.
#
# Silhouette (from the references): body rows 4-13, columns 2-13, stem 2 px
# wide rising to the upper right out of a notch in the top edge.
GOLD_ART = [
    "................",
    "................",
    ".........Ss.....",
    "........Ss......",
    ".....###s###....",
    "....########....",
    "...##########...",
    "...##########...",
    "...##########...",
    "...##########...",
    "...##########...",
    "....########....",
    "....########....",
    ".....######.....",
    "................",
    "................",
]
# Seven deliberate gold steps: white-hot core, yellow body, amber rim.
GOLD_PAL = [(253, 240, 158), (249, 220, 80), (245, 199, 30), (236, 176, 10),
            (216, 138, 8), (188, 104, 8)]
STEM_PAL = {"S": (186, 116, 40), "s": (126, 64, 12), "d": (98, 46, 6)}
# Purple rim of the enchanted apple, bright -> deep.  It stays violet all the
# way down: no black may ever appear where the purple rim belongs.
PURPLE_RIM = [(206, 110, 226), (184, 80, 204), (160, 52, 180),
              (136, 36, 158), (114, 24, 134)]
# Shading model, matched against Bild 2/3: a round body lit from the upper left
# with a tight specular core, every edge pixel one step darker.
APPLE_LIGHT = (5.2, 6.8, 6.6, 7.0, 4.6, 1.15)   # cx, cy, rx, ry, scale, gamma
APPLE_GLINT = (5.6, 7.0, 1.6, 2.8)               # hx, hy, core radius, halo


def _apple_mask(art, y, x):
    return 0 <= x < 16 and 0 <= y < 16 and art[y][x] != "."


def build_golden_apple():
    """Plain golden apple: warm gold, bright core, no purple anywhere."""
    cx, cy, rx, ry, scale, gamma = APPLE_LIGHT
    hx, hy, hr1, hr2 = APPLE_GLINT
    img = np.zeros((16, 16, 4), np.uint8)
    for y in range(16):
        for x in range(16):
            ch = GOLD_ART[y][x]
            if ch == ".":
                continue
            img[y, x, 3] = 255
            if ch in STEM_PAL:
                img[y, x, :3] = STEM_PAL[ch]
                continue
            d = np.hypot((x - cx) / rx, (y - cy) / ry)
            idx = int(np.clip(round((d ** gamma) * scale), 0, len(GOLD_PAL) - 1))
            gl = np.hypot(x - hx, y - hy)
            if gl <= hr1:
                idx = 0
            elif gl <= hr2:
                idx = min(idx, 1)
            if any(not _apple_mask(GOLD_ART, y + dy, x + dx)
                   for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                idx = min(len(GOLD_PAL) - 1, idx + 1)
            img[y, x, :3] = GOLD_PAL[idx]
    return Image.fromarray(img, "RGBA")


def build_enchanted_apple():
    """Same apple, closed purple rim all round, stem stays brown."""
    img = np.array(build_golden_apple())
    for y in range(16):
        for x in range(16):
            ch = GOLD_ART[y][x]
            if ch == "." or ch in STEM_PAL:
                continue
            if any(not _apple_mask(GOLD_ART, y + dy, x + dx)
                   for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                t = np.clip((y - 4) / 9.0 * 0.72 + (x - 2) / 11.0 * 0.28, 0, 1)
                img[y, x, :3] = PURPLE_RIM[int(round(t * (len(PURPLE_RIM) - 1)))]
    return Image.fromarray(img, "RGBA")


def build_weapons_and_items():
    out = TEX / "item"

    # --- swords / tools: identical shapes, only cleaned + lightly cooled -- #
    for tier in TIERS:
        for kind in KINDS:
            rel = f"textures/item/{tier}_{kind}.png"
            if not (VANILLA / rel).exists():
                continue
            img = load(rel)
            img = cool_metals(img, amount=0.09 if tier != "wooden" else 0.03)
            img = unsharp_rgba(img, radius=1.0, percent=90, threshold=1)
            save_img(img, STAGE / out / f"{tier}_{kind}.png")

    # --- netherite set + mace: rolled back to v3 (see stage()) ------------- #
    # The five v3 netherite tools return byte-for-byte; the eleven extra
    # netherite files v4 introduced are not written any more, so those items
    # fall back to Vanilla exactly as they were before v4.

    # --- elytra: white base, very light silver, a hint of ice blue -------- #
    for name in ("elytra", "elytra_broken"):
        save_img(stepped_palette(load(f"textures/item/{name}.png"),
                                 ELYTRA_PALETTE, (0.22, 0.55, 0.86), median=None),
                 STAGE / out / f"{name}.png")
    wings = VANILLA / "textures/entity/equipment/wings/elytra.png"
    if wings.exists():
        save_img(stepped_palette(load("textures/entity/equipment/wings/elytra.png"),
                                 ELYTRA_PALETTE, (0.22, 0.55, 0.86), median=None),
                 STAGE / TEX / "entity/equipment/wings/elytra.png")

    # --- trident: same silhouette, polished ----------------------------- #
    tri = load("textures/item/trident.png")
    tri = cool_metals(tri, amount=0.10, lum_min=100)
    tri = unsharp_rgba(tri, radius=1.0, percent=130, threshold=1)
    save_img(tri, STAGE / out / "trident.png")
    trit = VANILLA / "textures/item/trident_throwing.png"
    if trit.exists():
        save_img(unsharp_rgba(load("textures/item/trident_throwing.png")), STAGE / out / "trident_throwing.png")

    # --- golden apple: keep gold, add clean highlight ------------------- #
    ga = load("textures/item/golden_apple.png")
    ga = unsharp_rgba(ga, radius=1.0, percent=110, threshold=1)
    save_img(ga, STAGE / out / "golden_apple.png")

    # --- XP bottle: icy blue + white ------------------------------------ #
    xp = load("textures/item/experience_bottle.png")
    xp = force_hue(xp, 205, sat_min=0.09, sat_scale=0.80)   # -> icy blue
    xp = cool_metals(xp, amount=0.18, lum_min=150, sat_max=0.30)
    save_img(xp, STAGE / out / "experience_bottle.png")

    # --- golden apple (image-12) + enchanted golden apple (image-13) ------- #
    # Vanilla ships no separate texture for the enchanted one (the model reuses
    # golden_apple), so this file plus a model override is what makes the two
    # apples different.
    save_img(build_golden_apple(), STAGE / out / "golden_apple.png")
    save_img(build_enchanted_apple(), STAGE / out / "enchanted_golden_apple.png")
    save_bytes(json.dumps({
        "parent": "minecraft:item/generated",
        "textures": {"layer0": "minecraft:item/enchanted_golden_apple"},
    }, indent=2).encode(), STAGE / MDL / "item/enchanted_golden_apple.json")

    # --- ender pearl: unchanged design, slightly brighter ------------- #
    ep = load("textures/item/ender_pearl.png")
    ep = force_hue(ep, 208, sat_min=0.10, sat_scale=0.90)
    ep = cool_metals(ep, amount=0.12, lum_min=130, sat_max=0.32)
    ea = np.array(ep).astype(np.float32)
    ea[..., :3] = np.clip(ea[..., :3] * 1.12, 0, 255)
    save_img(Image.fromarray(ea.astype(np.uint8), "RGBA"),
             STAGE / out / "ender_pearl.png")

    # --- wind charge: rolled back to the v3 file (see stage()) ----------- #


# --------------------------------------------------------------------------- #
# End Crystal (entity only -- the held item icon stays Vanilla)
# --------------------------------------------------------------------------- #
def build_end_crystal():
    img = load("textures/entity/end_crystal/end_crystal.png")
    a = np.array(img).astype(np.float32)
    h, w = a.shape[:2]
    top = a[: h // 2]                      # crystal area (bottom half = obsidian base)
    rgb = top[..., :3]
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1)

    # magenta / purple core  ->  medium icy blue
    magenta = (sat > 0.18) & (rgb[..., 0] > 90) & (rgb[..., 2] > rgb[..., 1] + 20)
    hsv = np.array(Image.fromarray(rgb.astype(np.uint8), "RGB").convert("HSV")).astype(np.float32)
    hsv[..., 0][magenta] = 205 * 255.0 / 360.0
    hsv[..., 1][magenta] = np.clip(hsv[..., 1][magenta] * 0.85, 0, 255)
    top[..., :3] = np.array(
        Image.fromarray(hsv.astype(np.uint8), "HSV").convert("RGB"), dtype=np.float32
    )

    # whites / greys of the shell -> almost white, faintly blue, lightly transparent
    rgb = top[..., :3]
    greys = (rgb.max(-1) - rgb.min(-1) < 26) & (rgb.mean(-1) > 70)
    rgb[greys] = np.clip(rgb[greys] * 0.30 + np.array([244, 250, 255], dtype=np.float32) * 0.70, 0, 255)
    al = top[..., 3]
    al[greys] = np.clip(al[greys] * 0.88, 0, 255)
    # very subtle light-blue outer highlight on the brightest pixels
    bright = greys & (rgb.mean(-1) > 225)
    rgb[bright] = np.clip(rgb[bright] * 0.82 + np.array([186, 226, 255], dtype=np.float32) * 0.18, 0, 255)
    top[..., :3] = rgb
    top[..., 3] = al
    a[: h // 2] = top
    save_img(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA"),
             STAGE / TEX / "entity/end_crystal/end_crystal.png")


# --------------------------------------------------------------------------- #
# Enchantment glint (white + icy blue, additive)
# --------------------------------------------------------------------------- #
def build_glint(size=128, period=48.0):
    """Additive ice-blue glint.

    Phase 4 asks for a clearly stronger glint that is also readable on worn
    armour in third person.  The armour glint uses this same texture family
    (enchanted_glint_armor.png), so visibility is raised by *coverage* and
    brightness rather than by stretching any single stripe: two diagonal
    families with wide, bright cores plus a crossing shimmer.
    """
    y, x = np.mgrid[0:size, 0:size].astype(np.float32)

    def bands(t):
        d1 = np.abs(((t - 0.12 + 0.5) % 1.0) - 0.5)
        d2 = np.abs(((t - 0.48 + 0.5) % 1.0) - 0.5)
        return (np.clip(1 - d1 / 0.170, 0, 1) ** 2.0,
                np.clip(1 - d2 / 0.085, 0, 1) ** 2.4)

    b1, b2 = bands(((x + y) % period) / period)
    p2 = period * 1.37
    o1, o2 = bands(((x * 0.55 - y) % p2) / p2)
    # Phase 7: same design, ~10 % brighter overall so it reads on dark items
    v = 1.22 * b1 + 1.06 * b2 + 0.52 * o1 + 0.33 * o2

    # additive-friendly: black where there is no glint.  Phase 6: the design is
    # untouched, only slightly brighter with a discreet ice-blue cast.
    tint = np.array([0.76, 0.90, 1.0], dtype=np.float32)
    rgb = np.clip(v, 0, 1)[..., None] * tint * 255.0
    core = np.clip((v - 0.82) / 0.38, 0, 1)[..., None]
    rgb = rgb * (1 - core) + 255.0 * core

    out = np.dstack([np.clip(rgb, 0, 255), np.full_like(v, 255.0)])
    return Image.fromarray(out.astype(np.uint8), "RGBA")


def build_glint_files():
    # item glint: wide streaks.  armour glint: same look but a shorter period,
    # i.e. more streaks across the small third-person armour UVs.
    for name, period in (("enchanted_glint_item", 48.0), ("enchanted_glint_armor", 34.0)):
        rel = f"textures/misc/{name}.png"
        save_img(build_glint(period=period), STAGE / TEX / "misc" / f"{name}.png")
        copy_mcmeta(VANILLA / rel, STAGE / TEX / "misc" / f"{name}.png")


# --------------------------------------------------------------------------- #
# Low fire
# --------------------------------------------------------------------------- #
# Blue Low Fire -------------------------------------------------------------- #
# One texture drives BOTH cases: the `fire` block model (ground fire) and the
# screen overlay Minecraft renders around the camera when the player burns.
# Recolouring fire_0/fire_1 therefore changes ground fire and the burning
# overlay together, which is exactly what the brief asks for.
#
# Design notes:
#  * The vanilla flame is a solid mass in its lower rows; simply cropping it
#    yields a wall, so the flame is authored instead: three tapered tongues
#    with real gaps, 6 px tall (37.5% of the block) -> small and compact.
#  * Alpha in vanilla fire is binary (0/255) and fire renders with alpha cutout,
#    so partial transparency is pointless; the silhouette is what matters.
#  * Palette is deliberately narrow: medium icy blue body, pale cyan base, and a
#    single white-blue glint pixel per tall tongue. Nothing reaches pure white.
FIRE_BODY = (44, 112, 156)
FIRE_MID = (58, 134, 178)
FIRE_LIGHT = (76, 154, 196)
FIRE_CORE = (104, 180, 216)
FIRE_GLINT = (150, 204, 232)
FIRE_TONGUES = [(3.0, 4.4, 1.55, 0.0), (7.5, 6.0, 1.25, 1.9), (12.0, 4.0, 1.7, 3.4)]
FIRE_MAX_HEIGHT = 6


def _fire_frame(phase, tongues):
    """Build one 16x16 blue-flame frame."""
    size = 16
    heights = np.zeros(size)
    for c, h, taper, ph in tongues:
        hf = h + 0.7 * np.sin(phase + ph)
        for x in range(size):
            v = hf - taper * abs(x - c - 0.3 * np.sin(phase * 1.3 + ph))
            heights[x] = max(heights[x], v)
    heights = np.minimum(heights, FIRE_MAX_HEIGHT)

    mask = np.zeros((size, size), bool)
    col = np.zeros((size, size, 3), np.float32)
    for x in range(size):
        hh = int(round(heights[x]))
        if hh <= 0:
            continue
        top = size - hh
        for y in range(top, size):
            mask[y, x] = True
            f = (y - top) / max(hh - 1, 1)          # 0 = tip, 1 = base
            if f < 0.45:
                c = FIRE_BODY
            elif f < 0.72:
                c = FIRE_MID
            elif f < 0.90:
                c = FIRE_LIGHT
            else:
                c = FIRE_CORE
            col[y, x] = c
        # per-column base variation so the bottom is not one flat band
        if hh >= 3:
            jitter = int(2 * np.sin(x * 1.7) + 2) % 2
            base = FIRE_CORE if jitter else FIRE_LIGHT
            col[size - 1, x] = base
        # a single restrained white-blue glint under each tall tongue
        if hh >= 6:
            col[size - 1, x] = FIRE_GLINT
            col[size - 2, x] = FIRE_CORE
    out = np.zeros((size, size, 4), np.uint8)
    out[..., 3] = np.where(mask, 255, 0)
    out[..., :3] = np.where(mask[..., None], col, 0)
    return out


def build_blue_fire():
    """Write 32-frame animated blue fire to fire_0 / fire_1."""
    for idx, name in enumerate(("fire_0", "fire_1")):
        frames = []
        for i in range(32):
            phase = 2 * np.pi * i / 32 + (0.0 if idx == 0 else 1.7)
            tongues = [(c, h, t, ph + (0.0 if idx == 0 else 0.9))
                       for c, h, t, ph in FIRE_TONGUES]
            frames.append(_fire_frame(phase, tongues))
        sheet = np.concatenate(frames, axis=0)          # 16 x 512, 32 frames
        img = Image.fromarray(sheet, "RGBA")
        save_img(img, STAGE / TEX / "block" / f"{name}.png")
        copy_mcmeta(VANILLA / f"textures/block/{name}.png",
                    STAGE / TEX / "block" / f"{name}.png")


# --------------------------------------------------------------------------- #
# Models: Low Shield, Small Totem Pop
# --------------------------------------------------------------------------- #
def build_models():
    base = json.loads((VANILLA / "models/item/shield_blocking.json").read_text())
    disp = base["display"]
    # Vanilla blocking: translation [-15, 5, -11] / [5, 5, -11], scale 1.25.
    # Lowering = DECREASING the Y translation (empirically confirmed by a
    # 1.21.9 first-person before/after comparison, which used 5 -> -1.2 with
    # scale 1.25 -> 1.1). We go slightly further on scale for "low shield".
    disp["firstperson_righthand"] = {
        "rotation": [0, 180, -5],
        "translation": [-14, -1.5, -11],
        "scale": [1.0, 1.0, 1.0],
    }
    disp["firstperson_lefthand"] = {
        "rotation": [0, 180, -5],
        "translation": [5, -1.5, -11],
        "scale": [1.0, 1.0, 1.0],
    }
    save_bytes(json.dumps(base, indent=2).encode(), STAGE / MDL / "item/shield_blocking.json")

    totem = {
        "parent": "minecraft:item/generated",
        "textures": {"layer0": "minecraft:item/totem_of_undying"},
        "display": {
            "fixed": {
                "rotation": [0, 0, 0],
                "translation": [0, -3.2, 0],
                "scale": [0.35, 0.35, 0.35],
            }
        },
    }
    save_bytes(json.dumps(totem, indent=2).encode(),
               STAGE / MDL / "item/totem_of_undying.json")


# --------------------------------------------------------------------------- #
# Particles
# --------------------------------------------------------------------------- #
def build_particles():
    out = TEX / "particle"

    # hit / crit / sweep -> white with an icy cast, toned down slightly
    for i in range(8):
        for prefix in ("sweep_",):
            rel = f"textures/particle/{prefix}{i}.png"
            if not (VANILLA / rel).exists():
                continue
            img = cool_metals(load(rel), amount=0.16, lum_min=90, sat_max=0.30)
            save_img(scale_alpha(img, 0.82), STAGE / out / f"{prefix}{i}.png")
    for name in ("critical_hit", "enchanted_hit"):
        img = cool_metals(load(f"textures/particle/{name}.png"), amount=0.22, lum_min=90)
        save_img(scale_alpha(img, 0.85), STAGE / out / f"{name}.png")

    # damage indicator: keep readable, just clean it
    save_img(load("textures/particle/damage.png"), STAGE / out / "damage.png")

    # explosion: strongly reduced (shared by crystal / TNT / creeper explosions)
    for i in range(16):
        rel = f"textures/particle/explosion_{i}.png"
        if not (VANILLA / rel).exists():
            continue
        img = scale_alpha(load(rel), 0.42)
        img = cool_metals(img, amount=0.10, lum_min=200, sat_max=0.20)
        save_img(img, STAGE / out / f"explosion_{i}.png")


# --------------------------------------------------------------------------- #
# Respawn anchor (authored from upload image-7)
# --------------------------------------------------------------------------- #
# image-7 shows six 16x16 anchor faces rendered at ~178 px: four side faces with
# a growing blue core, one bright blue top face and one crack-covered bottom
# face.  Those tiles are soft (non-integer upscale, ~8 800 unique colours per
# tile), so down-sampling them yields mush with the thin veins averaged away.
# The palette and the design language are therefore taken from image-7 and the
# textures are re-authored at a true 16x16:
#   * colours are the measured image-7 clusters (see RA_ICE / RA_STONE below),
#   * the anchor's base form from Vanilla is kept (outer bevel, recessed panel,
#     glowing core in the upper middle, veins towards the bottom),
#   * every state shares one index map that is simply shifted, so the five
#     charge levels can never drift apart in hue.
# Colours measured from the reference sheet (image-7, the binding template for
# this pass): a grey-lavender outer frame, a near-black navy body, a mid grey
# arch moulding, a cyan crystal and a bright blue fracture web.
RA_FRAME = [(46, 50, 64), (62, 67, 84)]          # outer frame, shaded / lit
RA_PANEL = [(23, 26, 36), (32, 36, 48), (43, 48, 63)]
RA_ARCH = [(58, 64, 84), (80, 88, 112)]
RA_GEM = [(31, 127, 184), (79, 190, 232), (147, 227, 251), (201, 244, 254)]
RA_VEIN = [(20, 80, 118), (46, 132, 180), (88, 190, 230), (150, 228, 250)]
# Same shapes, no glow: the uncharged face(s) use this instead of the ice ramp.
RA_UNLIT_GEM = [(30, 34, 46), (40, 45, 60), (52, 58, 76), (64, 71, 92)]
RA_UNLIT_VEIN = [(26, 30, 42), (34, 39, 53), (42, 48, 64), (50, 57, 75)]

RA_PAL = {"#": RA_FRAME[1], "f": RA_FRAME[0], ",": RA_ARCH[0], "G": RA_ARCH[1],
          ".": RA_PANEL[0], "-": RA_PANEL[1], "~": RA_PANEL[2],
          "b": RA_GEM[0], "c": RA_GEM[1], "C": RA_GEM[2], "W": RA_GEM[3]}

# Side face: the reference's arch moulding with a cyan crystal inside, and the
# blue fracture web spreading over the lower half.  All four sides share this
# one texture, exactly as the reference sheet shows identical side views.
RA_SIDE_ART = [
    "################",   # 0
    "#--------------#",   # 1
    "#.....GGGG.....#",   # 2
    "#....G~~~~G....#",   # 3
    "#...G~~.bC.G...#",   # 4
    "#...G~.cWCcG...#",   # 5
    "#...G~.cCCbG...#",   # 6
    "#...G~~.cb.G...#",   # 7
    "#--------------#",   # 8
    "#..mmmM....mmM.#",   # 9
    "#mMm.m....Mm.m.#",   # 10
    "#m...m....m..m.#",   # 11
    "#m...M....mmMm.#",   # 12
    "#M........m....#",   # 13
    "#mm.......m....#",   # 14
    "#.mMmmmMmmmM...#",   # 15
]
RA_PAL["m"] = RA_VEIN[1]
RA_PAL["M"] = RA_VEIN[2]

RA_BOTTOM_ART = [
    "################",   # 0
    "#.mmmmmM.......#",   # 1
    "#mM....m.......#",   # 2
    "#m.....mmmmm...#",   # 3
    "#m.....m...mmmm#",   # 4
    "#m.....m...m..M#",   # 5
    "#m....Mm...m...#",   # 6
    "#m.........m...#",   # 7
    "#M.........M...#",   # 8
    "#..........m...#",   # 9
    "#........mmm...#",   # 10
    "#........m.....#",   # 11
    "#...MmmmmMmmmM.#",   # 12
    "#...m...m......#",   # 13
    "#..Mm...M......#",   # 14
    "#--------------#",   # 15
]

RA_TOP_ART = [
    "WW############WW",   # 0  bright corner blocks + frame
    "WW............WW",   # 1
    "#..............#",   # 2
    "#-.cccccccccc.-#",   # 3  glowing plate, nested rings
    "#-.cCCCCCCCCc.-#",   # 4
    "#-.cCWWWWWWCc.-#",   # 5
    "#-.cCWCCCCWCc.-#",   # 6
    "#-.cCWCCCCWCc.-#",   # 7
    "#-.cCWWWWWWCc.-#",   # 8
    "#-.cCCCCCCCCc.-#",   # 9
    "#-.cccccccccc.-#",   # 10
    "#..............#",   # 11
    "#--------------#",   # 12
    "#--------------#",   # 13
    "WW............WW",   # 14
    "WW############WW",   # 15
]


def _ra_assert(art):
    for row in art:
        assert len(row) == 16, (len(row), row)


def ra_render(art, lit=True):
    """Render an anchor face.  `lit=False` gives the same shapes unlit."""
    _ra_assert(art)
    gem = RA_GEM if lit else RA_UNLIT_GEM
    vein = RA_VEIN if lit else RA_UNLIT_VEIN
    img = np.zeros((16, 16, 4), np.uint8)
    img[..., 3] = 255
    for y, row in enumerate(art):
        for x, ch in enumerate(row):
            if ch in "bcCW":
                img[y, x, :3] = gem["bcCW".index(ch)]
            elif ch in "mM":
                img[y, x, :3] = vein["mM".index(ch) + 1]
            else:
                img[y, x, :3] = RA_PAL[ch]
    return Image.fromarray(img, "RGBA")


def build_respawn_anchor():
    out = STAGE / TEX / "block"
    # Charge 0 is the same geometry, unlit.  Charges 1-4 share one identical
    # texture -- the reference shows a single charged appearance, and the brief
    # asks for 1..4 to look the same.
    save_img(ra_render(RA_SIDE_ART, lit=False), out / "respawn_anchor_side0.png")
    for charge in (1, 2, 3, 4):
        save_img(ra_render(RA_SIDE_ART, lit=True),
                 out / f"respawn_anchor_side{charge}.png")
    # Underside never depends on the charge level.
    save_img(ra_render(RA_BOTTOM_ART, lit=True), out / "respawn_anchor_bottom.png")
    # Top: filled reference plate from charge 1 up, unlit below.
    save_img(ra_render(RA_TOP_ART, lit=True), out / "respawn_anchor_top.png")
    save_img(ra_render(RA_TOP_ART, lit=False), out / "respawn_anchor_top_off.png")

# --------------------------------------------------------------------------- #
# Menu background -- Phase 4: upload image-6, used byte-for-byte
# --------------------------------------------------------------------------- #
# The opaque panorama_overlay.png replaces the rotating panorama, so the title
# screen shows exactly the uploaded artwork.  No resize, no sharpening, no
# regeneration: the file is copied as-is.
TITLE_OVERLAY = "image-6.png"


# --------------------------------------------------------------------------- #
# Custom sky (optional OptiFine / FabricSkyBoxes add-on)
# --------------------------------------------------------------------------- #
# Vanilla cannot recolour the sky gradient: the sky colour is chosen by the
# dimension/biome in code, not by a texture. The resource pack can only reach
# textures/environment/*.  A real custom sky therefore needs OptiFine's
# "Custom Sky" feature (or FabricSkyBoxes / Nuit).
#
# We ship the artwork plus an OptiFine properties file. Everything here is
# inert in vanilla -- the pack works identically with or without OptiFine.
SKY_FACE_SIZE = 384

# OptiFine / MCPatcher custom-sky format: one texture holding the six cube
# faces in a 3 x 2 grid -- bottom, top, east / south, west, north.  The layout
# was verified against Skyboxify's SkyPart.java (the Fabric mod that reads
# OptiFine skies on 1.21+), which uses exactly these UV rectangles.
SKY_FACES = (("bottom", (0, -1, 0), (0, 0, 1)),
             ("top", (0, 1, 0), (0, 0, -1)),
             ("east", (1, 0, 0), (0, 1, 0)),
             ("south", (0, 0, 1), (0, 1, 0)),
             ("west", (-1, 0, 0), (0, 1, 0)),
             ("north", (0, 0, -1), (0, 1, 0)))


SKY_ZENITH = (11, 17, 32)
SKY_HORIZON = (26, 38, 62)
SKY_NADIR = (9, 13, 24)


def _sky_base():
    """Deterministic deep-space base: vertical gradient plus a star field.

    This exists so the sky can never fall back to black.  The reference artwork
    has genuinely black patches; overlaying it directly produced large black
    holes in game, so the artwork is screened on top of this base instead.
    """
    w, h = 2048, 1024
    y = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
    zen = np.array(SKY_ZENITH, np.float32)
    hor = np.array(SKY_HORIZON, np.float32)
    nad = np.array(SKY_NADIR, np.float32)
    top = zen + (hor - zen) * (y / 0.5)
    bot = hor + (nad - hor) * ((y - 0.5) / 0.5)
    img = np.where(y < 0.5, top, bot)
    img = np.repeat(img[:, None, :], w, axis=1)

    rng = np.random.default_rng(20261208)
    for _ in range(1400):
        sx = int(rng.integers(0, w))
        sy = int(rng.integers(int(h * 0.06), int(h * 0.94)))
        # compensate the equirect stretch so stars stay round near the poles
        lat = (sy / h - 0.5) * np.pi
        wgt = 1.0 / max(np.cos(lat), 0.18)
        br = float(rng.uniform(0.35, 1.0))
        rad = 1 if br < 0.8 else 2
        tw = max(1, int(round(rad * wgt)))
        for dy in range(-rad + 1, rad):
            for dx in range(-tw + 1, tw):
                yy = min(max(sy + dy, 0), h - 1)
                xx = (sx + dx) % w
                v = np.array(img[yy, xx], np.float32) + np.array([210, 226, 248], np.float32) * br
                img[yy, xx] = np.minimum(v, 255)
    return img


def _depinch(src):
    """Collapse the polar rows of an equirect panorama to their zonal mean.

    Near the poles every azimuth maps to a single row, so whatever the artwork
    has there gets stretched into a radial wedge.  Replacing the top and bottom
    bands with their average colour (faded in over the band) removes the wedge
    while keeping the local brightness, so no seam appears at the face borders.
    """
    h = src.shape[0]
    out = src.copy()
    span = max(2, int(h * 0.16))
    tops = np.arange(span)
    bots = np.arange(h - span, h)
    top_col = src[tops].reshape(-1, 3).mean(0)
    bot_col = src[bots].reshape(-1, 3).mean(0)
    for rows, col, flip in ((tops, top_col, True), (bots, bot_col, False)):
        for i, r in enumerate(rows):
            raw = i / (span - 1)
            w = raw if flip else 1.0 - raw      # 1.0 at the very pole row
            w = w * w * (3 - 2 * w)
            out[r] = src[r] * (1 - w) + col * w
    return out, top_col, bot_col


def _sample_equirect(src, u, v):
    h, w, _ = src.shape
    x = (u % 1.0) * w - 0.5
    y = np.clip(v, 0.0, 1.0) * (h - 1)
    x0 = np.floor(x).astype(np.int32)
    y0 = np.clip(np.floor(y).astype(np.int32), 0, h - 2)
    fx = (x - x0)[..., None]
    fy = (y - y0)[..., None]
    x0 %= w
    x1 = (x0 + 1) % w
    y1 = y0 + 1
    a = src[y0, x0] * (1 - fx) + src[y0, x1] * fx
    b = src[y1, x0] * (1 - fx) + src[y1, x1] * fx
    return a * (1 - fy) + b * fy


def _pole_cap(seed, base_rgb):
    """Star field drawn directly in face space.

    An equirect panorama degenerates at the poles: every azimuth collapses onto
    one row, which smears the artwork into a dark wedge on the top and bottom
    faces.  Painting those caps in face space instead keeps the sky seamless.
    """
    n = SKY_FACE_SIZE
    rng = np.random.default_rng(seed)
    cap = np.zeros((n, n, 3), np.float32)
    cap[:] = np.array(base_rgb, np.float32)
    for _ in range(int(n * n * 0.006)):
        x = int(rng.integers(0, n))
        y = int(rng.integers(0, n))
        br = float(rng.uniform(0.25, 1.0))
        add = np.array([210, 226, 248], np.float32) * br
        cap[y, x] = np.minimum(cap[y, x] + add, 255)
        if br > 0.85:
            for dy, dx in ((0, 1), (1, 0), (-1, 0), (0, -1)):
                yy, xx = y + dy, x + dx
                if 0 <= yy < n and 0 <= xx < n:
                    cap[yy, xx] = np.minimum(cap[yy, xx] + add * 0.45, 255)
    return cap


def _cube_face(src, forward, up, cap_top=None, cap_bot=None):
    n = SKY_FACE_SIZE
    f = np.array(forward, np.float32)
    up = np.array(up, np.float32)
    r = np.cross(f, up)
    r /= np.linalg.norm(r)
    up = np.cross(r, f)
    lin = (np.arange(n, dtype=np.float32) + 0.5) / n * 2.0 - 1.0
    yy, xx = np.meshgrid(lin, lin, indexing="ij")
    d = (f[None, None, :] + xx[..., None] * r[None, None, :]
         - yy[..., None] * up[None, None, :])
    d /= np.linalg.norm(d, axis=-1, keepdims=True)
    az = np.arctan2(d[..., 0], -d[..., 2])
    el = np.arcsin(np.clip(d[..., 1], -1, 1))
    col = _sample_equirect(src, az / (2 * np.pi) + 0.5, 0.5 - el / np.pi)
    if cap_top is not None:
        # The blend weight depends only on the view direction, so neighbouring
        # faces agree exactly on the shared border and no seam can appear.
        t = np.clip((np.abs(d[..., 1]) - 0.55) / 0.38, 0.0, 1.0)
        t = (t * t * (3 - 2 * t))[..., None]         # smoothstep
        cap = np.where(d[..., 1:2] > 0, cap_top, cap_bot)
        col = col * (1 - t) + cap * t
    return col


def build_sky_cubemap():
    """Project the artwork onto a real cube so the sky turns with the camera."""
    base = _sky_base()
    art = Image.open(UPLOADS / "image-11.png").convert("RGB").resize(
        (2048, 1024), Image.Resampling.LANCZOS)
    ara = np.asarray(art, np.float32)
    # screen blend: the artwork's bright nebulae win, its black patches fall back
    # to the star base, so no face can ever be pure black
    src = 255.0 - (255.0 - base) * (255.0 - ara) / 255.0
    canvas = Image.new("RGB", (3 * SKY_FACE_SIZE, 2 * SKY_FACE_SIZE))
    src, top_col, bot_col = _depinch(src)
    cap_top = _pole_cap(0x5C1, top_col)
    cap_bot = _pole_cap(0x9A7, bot_col)
    for idx, (name, forward, up) in enumerate(SKY_FACES):
        face = _cube_face(src, forward, up, cap_top, cap_bot)
        canvas.paste(Image.fromarray(np.clip(face, 0, 255).astype(np.uint8), "RGB"),
                     ((idx % 3) * SKY_FACE_SIZE, (idx // 3) * SKY_FACE_SIZE))
    return canvas


def build_custom_sky():
    """Optional 3D sky.  Vanilla ignores these files, so the pack stays fully
    valid without any mod; OptiFine or Skyboxify (Fabric) render the cubemap."""
    sky = build_sky_cubemap()
    props = ("# J7YX Ice-Blue Space -- OptiFine / MCPatcher custom sky\n"
             "# world0 = Overworld.  Read by OptiFine and by Skyboxify (Fabric).\n"
             "source=./sky1.png\n"
             "blend=alpha\n"
             "rotate=false\n")
    for base in ("optifine/sky/world0", "mcpatcher/sky/world0"):
        d = STAGE / "assets/minecraft" / base
        d.mkdir(parents=True, exist_ok=True)
        sky.save(d / "sky1.png")
        (d / "sky1.properties").write_text(props)


# --------------------------------------------------------------------------- #
# pack.mcmeta
# --------------------------------------------------------------------------- #
DESCRIPTION = [
    # Phase 4: the old description text is gone; only the credit line remains,
    # with its existing two-tone colouring and no added decoration.
    {"text": "Made by ", "color": "#AAAAAA"},
    {"text": "PARZ1WAL", "color": "#FF55FF"},
]


def write_pack_mcmeta():
    meta = {
        "pack": {
            "min_format": [75, 0],
            "max_format": [75, 0],
            "description": DESCRIPTION,
        }
    }
    save_bytes(json.dumps(meta, indent=2).encode(), STAGE / "pack.mcmeta")


# --------------------------------------------------------------------------- #
# Assembly
# --------------------------------------------------------------------------- #
def transparent_button(src):
    arr = np.zeros_like(np.array(Image.open(src).convert("RGBA")))
    return Image.fromarray(arr, "RGBA")


def stage():
    if STAGE.exists():
        shutil.rmtree(STAGE)
    (STAGE / TEX).mkdir(parents=True)

    write_pack_mcmeta()
    shutil.copy2(UPLOADS / "image-1.png", STAGE / "pack.png")

    # ---- GUI (v1 behaviour, preserved) --------------------------------- #
    for src in sorted((VANILLA / "textures/gui/container").rglob("*.png")):
        dst = STAGE / TEX / src.relative_to(VANILLA / "textures")
        if src.name == "inventory.png":
            # Phase 5: the v4 logo re-spacing was rejected -> v3 sheet verbatim
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(RESTORE / "inventory.png", dst)
        else:
            save_img(remap_greys(Image.open(src)), dst)

    for src in sorted((VANILLA / "textures/gui/sprites/container/slot").glob("*.png")):
        save_img(remap_greys(Image.open(src)),
                 STAGE / TEX / src.relative_to(VANILLA / "textures"))

    for src in sorted((VANILLA / "textures/gui/sprites/container/inventory").glob("*.png")):
        save_remap(src, STAGE / TEX / src.relative_to(VANILLA / "textures"))
    for name in ("slot_highlight_back.png", "slot_highlight_front.png"):
        src = VANILLA / "textures/gui/sprites/container" / name
        if src.exists():
            save_remap(src, STAGE / TEX / src.relative_to(VANILLA / "textures"))

    for src in sorted((VANILLA / "textures/gui/sprites/hud").rglob("*.png")):
        dst = STAGE / TEX / src.relative_to(VANILLA / "textures")
        if src.name == "crosshair.png":
            copy_with_mcmeta(src, dst)
        else:
            save_remap(src, dst)

    for name in ("button.png", "button_highlighted.png"):
        save_img(transparent_button(VANILLA / "textures/gui/sprites/recipe_book" / name),
                 STAGE / TEX / "gui/sprites/recipe_book" / name)
    save_remap(VANILLA / "textures/gui/recipe_book.png", STAGE / TEX / "gui/recipe_book.png")

    for src_name, rel in RESTORED_V3.items():
        dst = STAGE / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(RESTORE / src_name, dst)

    title_dst = STAGE / TEX / "gui/title/background/panorama_overlay.png"
    title_dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(UPLOADS / TITLE_OVERLAY, title_dst)

    # ---- Totem + everything new ---------------------------------------- #
    save_img(build_totem(), STAGE / TEX / "item/totem_of_undying.png")
    build_blocks()
    build_respawn_anchor()
    build_weapons_and_items()
    build_end_crystal()
    build_glint_files()
    build_blue_fire()
    build_models()
    build_particles()
    build_custom_sky()


def zip_pack():
    if ZIP_PATH.exists():
        ZIP_PATH.unlink()
    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(STAGE.rglob("*")):
            if p.is_file():
                z.write(p, p.relative_to(STAGE))
    return ZIP_PATH


# --------------------------------------------------------------------------- #
# Previews
# --------------------------------------------------------------------------- #
def sheet(items, cell=64, cols=8, bg=(20, 22, 28, 255), scale=1):
    rows = (len(items) + cols - 1) // cols
    img = Image.new("RGBA", (cols * cell, rows * cell), bg)
    for i, (label, im) in enumerate(items):
        if im is None:
            continue
        im = im.convert("RGBA")
        sc = min((cell - 6) / max(im.width, 1), (cell - 6) / max(im.height, 1))
        im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))),
                       Image.Resampling.NEAREST)
        img.alpha_composite(im, ((i % cols) * cell + 3, (i // cols) * cell + 3))
    if scale != 1:
        img = img.resize((img.width * scale, img.height * scale), Image.Resampling.NEAREST)
    return img


def previews():
    inv = Image.open(STAGE / TEX / "gui/container/inventory.png").convert("RGBA")
    inv.crop((0, 0, 176, 166)).resize((176 * 5, 166 * 5), Image.Resampling.NEAREST).save(
        PREVIEW / "inventory_5x.png")
    inv.crop((94, 54, 176, 84)).resize((82 * 9, 30 * 9), Image.Resampling.NEAREST).save(
        PREVIEW / "logo_9x.png")

    tot = Image.open(STAGE / TEX / "item/totem_of_undying.png").convert("RGBA")
    tot.resize((256, 256), Image.Resampling.NEAREST).save(PREVIEW / "totem_16x.png")

    # blocks
    names = ["stone", "smooth_stone", "cobblestone", "stone_bricks", "deepslate",
             "cobbled_deepslate", "polished_deepslate", "deepslate_bricks",
             "dirt", "coarse_dirt", "obsidian", "bedrock", "glass", "cobweb"]
    block_items = []
    for n in names:
        p = STAGE / TEX / "block" / f"{n}.png"
        block_items.append((n, Image.open(p).convert("RGBA") if p.exists() else None))
    sheet(block_items, cell=72, cols=7, scale=2).save(PREVIEW / "blocks.png")

    # weapons / tools / items
    items = []
    for tier in TIERS:
        p = STAGE / TEX / "item" / f"{tier}_sword.png"
        if p.exists():
            items.append((tier, Image.open(p).convert("RGBA")))
    for n in ["mace", "trident", "golden_apple", "experience_bottle",
              "ender_pearl", "wind_charge", "totem_of_undying"]:
        p = STAGE / TEX / "item" / f"{n}.png"
        if p.exists():
            items.append((n, Image.open(p).convert("RGBA")))
    sheet(items, cell=64, cols=7, scale=3).save(PREVIEW / "items.png")

    # glint tiled preview
    g = Image.open(STAGE / TEX / "misc/enchanted_glint_item.png").convert("RGBA")
    g.resize((256, 256), Image.Resampling.NEAREST).save(PREVIEW / "glint.png")

    # crystal
    cr = Image.open(STAGE / TEX / "entity/end_crystal/end_crystal.png").convert("RGBA")
    cr.resize((cr.width * 3, cr.height * 3), Image.Resampling.NEAREST).save(PREVIEW / "crystal.png")

    # fire (first frame, all 32 frames side by side)
    fire = Image.open(STAGE / TEX / "block/fire_0.png").convert("RGBA")
    fw = fire.width
    frames = [fire.crop((0, i * fw, fw, (i + 1) * fw)) for i in range(fire.height // fw)]
    strip = Image.new("RGBA", (fw * len(frames), fw), (12, 12, 16, 255))
    for i, f in enumerate(frames):
        strip.alpha_composite(f, (i * fw, 0))
    strip.resize((fw * len(frames) * 3, fw * 3), Image.Resampling.NEAREST).save(PREVIEW / "fire.png")

    # particles strip
    parts = []
    for n in ["critical_hit", "enchanted_hit", "damage", "sweep_0", "sweep_4",
              "explosion_0", "explosion_6", "explosion_12"]:
        p = STAGE / TEX / "particle" / f"{n}.png"
        if p.exists():
            parts.append((n, Image.open(p).convert("RGBA")))
    sheet(parts, cell=72, cols=8, scale=2).save(PREVIEW / "particles.png")

    # ---- Phase 4 preview sheets ----------------------------------------- #
    def tiled(name, times=2):
        im = Image.open(STAGE / TEX / "block" / f"{name}.png").convert("RGBA")
        t = Image.new("RGBA", (im.width * times, im.height * times))
        for yy in range(times):
            for xx in range(times):
                t.alpha_composite(im, (xx * im.width, yy * im.height))
        return t

    # respawn anchor: all five side states + bottom + top_off + top frames
    ra_names = [f"respawn_anchor_side{i}" for i in range(5)] + \
               ["respawn_anchor_bottom", "respawn_anchor_top_off"]
    cell = 128
    ra = Image.new("RGBA", (len(ra_names) * (cell + 8) + 8, cell * 2 + 30),
                   (26, 28, 34, 255))
    for i, n in enumerate(ra_names):
        im = Image.open(STAGE / TEX / "block" / f"{n}.png").convert("RGBA")
        ra.alpha_composite(im.resize((cell, cell), Image.Resampling.NEAREST),
                           (8 + i * (cell + 8), 8))
    top = Image.open(STAGE / TEX / "block/respawn_anchor_top.png").convert("RGBA")
    for i, f in enumerate((0, 8, 16, 24)):
        im = top.crop((0, f * 16, 16, f * 16 + 16))
        ra.alpha_composite(im.resize((cell, cell), Image.Resampling.NEAREST),
                           (8 + i * (cell + 8), cell + 20))
    ra.save(PREVIEW / "anchor.png")

    # reworked blocks, each shown 2x2 so tiling seams are visible
    bnames = ["stone", "deepslate", "dirt", "grass_block_side", "grass_block_top",
              "obsidian", "glowstone"]
    blocks = Image.new("RGBA", (len(bnames) * (cell + 8) + 8, cell + 16),
                       (26, 28, 34, 255))
    for i, n in enumerate(bnames):
        blocks.alpha_composite(
            tiled(n).resize((cell, cell), Image.Resampling.NEAREST),
            (8 + i * (cell + 8), 8))
    blocks.save(PREVIEW / "blocks_phase4.png")

    # netherite set + the other reworked items
    p4_items = [f"netherite_{n}" for n in NETHERITE_ITEMS]
    p4_items += ["mace", "elytra", "elytra_broken", "wind_charge",
                 "ender_pearl", "golden_apple", "enchanted_golden_apple"]
    sheet([(n, Image.open(STAGE / TEX / "item" / f"{n}.png").convert("RGBA"))
           for n in p4_items
           if (STAGE / TEX / "item" / f"{n}.png").exists()],
          cell=64, cols=8, scale=3).save(PREVIEW / "items_phase4.png")

    # glint comparison is generated from the pack file itself
    g = Image.open(STAGE / TEX / "misc/enchanted_glint_armor.png").convert("RGB")
    g.resize((256, 256), Image.Resampling.NEAREST).save(PREVIEW / "glint_armor.png")

    # menu background
    bg = Image.open(STAGE / TEX / "gui/title/background/panorama_overlay.png").convert("RGB")
    bg.resize((896, 504), Image.Resampling.LANCZOS).save(PREVIEW / "menu_bg_new.png")


def main():
    stage()
    z = zip_pack()
    previews()
    files = [p for p in STAGE.rglob("*") if p.is_file()]
    print(f"Staged {len(files)} files -> {z}")
    print(f"ZIP size: {z.stat().st_size / 1024 / 1024:.2f} MiB")


if __name__ == "__main__":
    main()
