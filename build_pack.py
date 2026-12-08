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
    med = src.convert("RGB").filter(ImageFilter.MedianFilter(median))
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
# A7YZ logo (quality pass)
# --------------------------------------------------------------------------- #
LOGO_SIZE = (68, 21)     # native GUI px -- up from 59x18 for readability
LOGO_POS = (100, 59)     # left, top   (centred under the crafting grid)


def extract_logo(target_w=LOGO_SIZE[0], target_h=LOGO_SIZE[1]):
    """Alpha-matte the A7YZ lettering from the reference, downscale correctly.

    v1 downscaled straight (non-premultiplied) RGBA, which bleeds the colour
    of fully transparent pixels into the edges and produces dirty fringes.
    v2 premultiplies first, resizes each channel, unpremultiplies, then
    sharpens -- no fringing, much cleaner letterforms.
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
STONE_BRICK_LEVELS = [(104, 104, 104), (118, 118, 118), (131, 131, 131), (144, 144, 144)]
COBBLE_LEVELS = [(96, 96, 96), (109, 109, 109), (123, 123, 123), (138, 138, 138), (154, 154, 154)]
DEEPSLATE_LEVELS = [(46, 46, 52), (58, 58, 65), (72, 72, 80)]
DEEPSLATE_BRICK_LEVELS = [(44, 44, 50), (56, 56, 63), (68, 68, 76), (80, 80, 90)]
DIRT_LEVELS = [(86, 62, 45), (101, 73, 52), (116, 84, 60), (130, 95, 68), (145, 107, 77)]


def build_blocks():
    """Cleaned Vanilla-inspired block textures."""
    out = TEX / "block"

    # --- stone ---------------------------------------------------------- #
    stone = quantize_levels(load("textures/block/stone.png"), STONE_LEVELS)
    save_img(stone, STAGE / out / "stone.png")
    smooth = quantize_levels(load("textures/block/smooth_stone.png"),
                             [(122, 122, 122), (127, 127, 127), (133, 133, 133)])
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
    save_img(quantize_levels(load("textures/block/deepslate.png"), DEEPSLATE_LEVELS),
             STAGE / out / "deepslate.png")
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
    save_img(quantize_levels(load("textures/block/dirt.png"), DIRT_LEVELS), STAGE / out / "dirt.png")
    save_img(quantize_levels(load("textures/block/coarse_dirt.png"), DIRT_LEVELS),
             STAGE / out / "coarse_dirt.png")

    # --- obsidian: very dark + subtle icy highlights --------------------- #
    a = np.array(load("textures/block/obsidian.png")).astype(np.float32)
    lum = a[..., :3].mean(-1)
    lo, hi = np.percentile(lum, 25), np.percentile(lum, 99)
    t = np.clip((lum - lo) / max(hi - lo, 1), 0, 1)
    dark = np.array([8, 7, 14], dtype=np.float32)
    mid = np.array([19, 18, 32], dtype=np.float32)
    ice = np.array([58, 84, 116], dtype=np.float32)   # muted, not neon
    # only the brightest few percent get any blue at all
    blue = np.clip((t - 0.78) / 0.22, 0, 1)[..., None]
    base = np.where(t[..., None] < 0.55,
                    dark + (mid - dark) * (t[..., None] / 0.55),
                    mid + (ice - mid) * ((t[..., None] - 0.55) / 0.45) * 0.55)
    col = base * (1 - blue) + ice * blue
    a[..., :3] = col
    save_img(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA"),
             STAGE / out / "obsidian.png")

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

    # --- mace ----------------------------------------------------------- #
    mace = load("textures/item/mace.png")
    mace = cool_metals(mace, amount=0.14, lum_min=95)
    mace = unsharp_rgba(mace, radius=1.0, percent=140, threshold=1)
    save_img(mace, STAGE / out / "mace.png")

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

    # --- ender pearl: teal -> medium/light blue ------------------------- #
    ep = load("textures/item/ender_pearl.png")
    ep = force_hue(ep, 208, sat_min=0.10, sat_scale=0.90)
    ep = cool_metals(ep, amount=0.12, lum_min=130, sat_max=0.32)
    save_img(ep, STAGE / out / "ender_pearl.png")

    # --- wind charge: white + subtle icy blue --------------------------- #
    wc = load("textures/item/wind_charge.png")
    wc = cool_metals(wc, amount=0.16, lum_min=110, sat_max=0.40)
    wc = unsharp_rgba(wc, radius=1.0, percent=110, threshold=1)
    save_img(wc, STAGE / out / "wind_charge.png")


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
def build_glint(size=128, period=64.0):
    y, x = np.mgrid[0:size, 0:size].astype(np.float32)

    def bands(t):
        d1 = np.abs(((t - 0.10 + 0.5) % 1.0) - 0.5)
        d2 = np.abs(((t - 0.46 + 0.5) % 1.0) - 0.5)
        return (np.clip(1 - d1 / 0.115, 0, 1) ** 2.4,
                np.clip(1 - d2 / 0.062, 0, 1) ** 3.0)

    b1, b2 = bands(((x + y) % period) / period)
    v = 0.92 * b1 + 0.62 * b2

    # gentle orthogonal shimmer so the glint is not a single flat stripe set
    o1, _ = bands(((x * 0.5 - y) % period) / period)
    v = np.clip(v + 0.16 * o1, 0, 1)

    # additive-friendly: black where there is no glint
    tint = np.array([0.76, 0.88, 1.0], dtype=np.float32)
    rgb = (v[..., None] * tint) * 255.0
    # a pure-white core on the strongest streaks
    core = np.clip((v - 0.72) / 0.28, 0, 1)[..., None]
    rgb = rgb * (1 - core) + 255.0 * core

    out = np.dstack([np.clip(rgb, 0, 255), np.full_like(v, 255.0)])
    return Image.fromarray(out.astype(np.uint8), "RGBA")


def build_glint_files():
    for name in ("enchanted_glint_item", "enchanted_glint_armor"):
        rel = f"textures/misc/{name}.png"
        save_img(build_glint(), STAGE / TEX / "misc" / f"{name}.png")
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
# Menu background (supersampled + sharpened)
# --------------------------------------------------------------------------- #
def build_menu_background(target=(1920, 1080)):
    im = Image.open(UPLOADS / "image-2.png").convert("RGB")
    big = im.resize((im.width * 2, im.height * 2), Image.Resampling.LANCZOS)
    big = big.filter(ImageFilter.UnsharpMask(radius=3.0, percent=115, threshold=2))
    out = big.resize(target, Image.Resampling.LANCZOS)
    out = out.filter(ImageFilter.UnsharpMask(radius=1.5, percent=85, threshold=2))
    return out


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
SKY_TOP = (79, 159, 216)
SKY_MID = (140, 196, 232)
SKY_HORIZON = (211, 232, 245)


def build_sky_texture(size=(1024, 512)):
    w, h = size
    rng = np.random.default_rng(20260808)

    # soft vertical gradient: natural blue -> pale icy blue at the horizon
    y = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
    top = np.array(SKY_TOP, np.float32)
    mid = np.array(SKY_MID, np.float32)
    hor = np.array(SKY_HORIZON, np.float32)
    t1 = min(1.0, 0.55)
    grad = np.where(y < t1,
                    top + (mid - top) * (y / t1),
                    mid + (hor - mid) * ((y - t1) / (1 - t1)))
    grad = np.repeat(grad[:, None, :], w, axis=1)

    # soft clouds: low-frequency value noise, feathered (no hard pixel edges)
    small = rng.random((h // 32, w // 32)).astype(np.float32)
    n = np.array(Image.fromarray((small * 255).astype(np.uint8), "L").resize(
        (w, h), Image.Resampling.BICUBIC), dtype=np.float32) / 255.0
    n = np.array(Image.fromarray((n * 255).astype(np.uint8), "L").filter(
        ImageFilter.GaussianBlur(9)), dtype=np.float32) / 255.0
    n = (n - n.min()) / max(n.max() - n.min(), 1e-6)

    band = np.exp(-((y - 0.42) ** 2) / (2 * 0.26 ** 2))       # clouds mid-sky
    cover = np.clip((n - 0.52) / 0.30, 0, 1) * band
    cover = cover ** 1.15

    white = np.array([255, 255, 255], np.float32)
    img = grad * (1 - cover[..., None]) + white * cover[..., None]
    out = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB")
    return out


def build_custom_sky():
    sky = build_sky_texture()
    # canonical artwork (usable by FabricSkyBoxes / Nuit configs)
    env = STAGE / TEX / "environment"
    env.mkdir(parents=True, exist_ok=True)
    sky.save(env / "j7yx_sky.png")
    # OptiFine "Custom Sky" -> always visible, no fade
    of = STAGE / "assets/minecraft/optifine/sky/world0"
    of.mkdir(parents=True, exist_ok=True)
    sky.save(of / "sky1.png")
    (of / "sky1.properties").write_text(
        "# J7YX clean daytime sky -- OptiFine Custom Sky (world0 = Overworld)\n"
        "# Always visible, no fade. Delete the optifine/ folder to disable.\n"
        "source=./sky1.png\n"
        "startFadeIn=-1\n"
        "endFadeOut=-1\n"
        "blend=alpha\n"
        "speed=1.0\n"
        "axis=0.0\n"
    )


# --------------------------------------------------------------------------- #
# pack.mcmeta
# --------------------------------------------------------------------------- #
DESCRIPTION = [
    # Kept to <=26 chars per line so nothing wraps in the pack list.
    {"text": "J7YX 100 FOLLOWER PACK", "color": "#8FD6FF", "bold": True},
    {"text": "\n"},
    {"text": "Icy-blue Vanilla+ PvP", "color": "#C9DAE8"},
    {"text": "\n"},
    {"text": "1.21.11", "color": "#9FB6C9"},
    {"text": "  \u00b7  ", "color": "#5B7488"},
    {"text": "Low Fire / Glint", "color": "#7E97AC"},
    {"text": "\n"},
    {"text": "Made by ", "color": "#AAAAAA"},
    {"text": "PARZ1VAL", "color": "#FF55FF"},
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
            save_img(build_inventory(), dst)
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

    save_img(build_menu_background(), STAGE / TEX / "gui/title/background/panorama_overlay.png")

    # ---- Totem + everything new ---------------------------------------- #
    save_img(build_totem(), STAGE / TEX / "item/totem_of_undying.png")
    build_blocks()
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
