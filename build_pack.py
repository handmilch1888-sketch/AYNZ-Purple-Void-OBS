#!/usr/bin/env python3
"""
J7YX 100 Follower Pack -- build script
Minecraft Java Edition 1.21.11 resource pack generator.

Produces an installable ZIP:
  J7YX_100_Follower_Pack_1.21.11.zip

Contents
--------
* pack.mcmeta                       (resource format [75, 0] for 1.21.11)
* pack.png                          (image-1.png, unmodified)
* textures/gui/container/*.png      (ALL container sheets, icy-blue palette remap)
*   - inventory.png                 (+ dark slate player box, + A7YZ metallic logo)
* textures/gui/sprites/container/slot/*.png        (grey outlines -> icy blue)
* textures/gui/sprites/container/inventory/effect_background*.png (+ .mcmeta)
* textures/gui/sprites/container/slot_highlight_*.png              (+ .mcmeta)
* textures/gui/sprites/hud/**       (hotbar / xp / armor / bars -> icy blue;
                                     crosshair.png kept pure white for PvP)
* textures/gui/sprites/recipe_book/button*.png     (made fully transparent)
* textures/gui/title/background/panorama_overlay.png (image-2.png, static menu)
* textures/item/totem_of_undying.png               (blue eyes, 8 pixels only)

Design rules (from the FINAL implementation spec)
-------------------------------------------------
* Vanilla shapes / proportions / layout are preserved everywhere.
* Only *pure grey* pixels (R==G==B) are remapped to the icy-blue palette.
  Colored GUI illustrations (anvil, beacon gold, enchanting book, ...) and
  colored slot item-icons are left untouched.
* Container sheets stay at native 256x256. The visible GUI is the top-left
  176x166 region; Minecraft hardcodes that UV mapping, so upscaling the
  sheet would break the GUI. The A7YZ logo is therefore placed at native
  resolution.
* No character portrait, no skin, no extra branding, no totem decoration.
"""

import json
import shutil
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image

# --------------------------------------------------------------------------- #
# Paths
# --------------------------------------------------------------------------- #
VANILLA = Path("/tmp/vanilla-1.21.11/assets/minecraft")
UPLOADS = Path("/tmp/arena-coding-uploads")
REPO = Path("/home/user/AYNZ-Purple-Void-OBS")
STAGE = REPO / "J7YX_100_Follower_Pack_1.21.11"          # staged folder
ZIP_PATH = REPO / "J7YX_100_Follower_Pack_1.21.11.zip"   # final deliverable
PREVIEW = Path("/tmp/pack_preview")
PREVIEW.mkdir(parents=True, exist_ok=True)

# --------------------------------------------------------------------------- #
# Icy-blue palette (sampled from image-4.png)
#   vanilla grey  ->  icy blue
# --------------------------------------------------------------------------- #
ANCHORS = [
    (0,   (14, 18, 24)),     # outer border            #0e1218
    (55,  (74, 98, 122)),    # slot top/left border    #4a627a
    (85,  (83, 106, 128)),   # shadow bevel            #536a80
    (139, (134, 161, 182)),  # slot interior / arrow   #86a1b6
    (198, (180, 202, 222)),  # main panel fill         #b4cade
    (255, (214, 232, 248)),  # bevel highlight         #d6e8f8
]
PLAYER_BOX = (51, 67, 82)   # dark slate player preview box  #334352
SLOT_OUTLINE = (57, 85, 107)  # empty armor/offhand outline  #39556b


def build_lut():
    """256-entry per-channel LUT mapping vanilla grey -> icy blue."""
    xs = np.array([a[0] for a in ANCHORS], dtype=float)
    lut = np.zeros((256, 3), dtype=np.uint8)
    for ch in range(3):
        ys = np.array([a[1][ch] for a in ANCHORS], dtype=float)
        lut[:, ch] = np.interp(np.arange(256), xs, ys).astype(np.uint8)
    return lut


LUT = build_lut()


def remap_greys(img: Image.Image) -> Image.Image:
    """Recolor pure-grey pixels (alpha>0) through the icy-blue LUT.

    Non-grey pixels (colored illustrations / item icons) and fully
    transparent pixels are preserved exactly.
    """
    arr = np.array(img.convert("RGBA"))
    r, g, b, a = arr[..., 0], arr[..., 1], arr[..., 2], arr[..., 3]
    grey = (r == g) & (g == b) & (a > 0)
    if grey.any():
        idx = r[grey].astype(np.intp)
        arr[grey, 0] = LUT[idx, 0]
        arr[grey, 1] = LUT[idx, 1]
        arr[grey, 2] = LUT[idx, 2]
    return Image.fromarray(arr, "RGBA")


def save_img(img: Image.Image, dst: Path):
    """Save an image, creating parent directories as needed."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    img.save(dst)


def save_remap(src: Path, dst: Path):
    """Grey-remap a vanilla png into the pack, carrying its .mcmeta over."""
    save_img(remap_greys(Image.open(src)), dst)
    mcmeta = src.with_suffix(".png.mcmeta")
    if mcmeta.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(mcmeta, dst.with_suffix(".png.mcmeta"))


def copy_with_mcmeta(src: Path, dst: Path):
    """Copy a png (and its .mcmeta, if present) into the staged pack."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    mcmeta = src.with_suffix(".png.mcmeta")
    if mcmeta.exists():
        shutil.copy2(mcmeta, dst.with_suffix(".png.mcmeta"))


# --------------------------------------------------------------------------- #
# A7YZ logo extraction (from image-4.png, the primary design reference)
# --------------------------------------------------------------------------- #
def extract_logo(target_w=59, target_h=18):
    """Extract the metallic A7YZ lettering, alpha-matted, downscaled.

    image-4.png is a 1344x756 screenshot. The GUI's light panel occupies
    x 303..1033, y 30..720, i.e. the 176x166 GUI at origin (298.8, 25.8)
    and scale ~4.21x. The logo sits below the crafting grid and right of
    the offhand slot; its tight box in screenshot coords is
    x 738..988, y 282..359 => GUI coords x 104..164, y 61..79.

    The crop below is chosen to contain NOTHING but the lettering (it
    starts below the crafting-slot bottoms and right of the offhand slot),
    so the trimmed matte is free of stray GUI fragments.
    """
    im4 = Image.open(UPLOADS / "image-4.png").convert("RGB")
    # Tight crop: below the crafting slots, right of the offhand slot.
    crop = im4.crop((700, 270, 1002, 372))
    arr = np.array(crop).astype(np.float64)

    # Panel background colour = median of the crop border.
    border = np.concatenate([
        arr[0, :, :], arr[-1, :, :], arr[:, 0, :], arr[:, -1, :],
    ])
    bg = np.median(border, axis=0)

    # Alpha matte: distance from panel colour -> coverage.
    dist = np.sqrt(((arr - bg) ** 2).sum(axis=2))
    alpha = np.clip((dist - 12.0) / 40.0, 0.0, 1.0)

    # Un-premultiply so edge pixels keep the true letter colour.
    rgb = np.where(
        alpha[..., None] > 1e-6,
        (arr - bg * (1.0 - alpha[..., None])) / np.maximum(alpha[..., None], 1e-6),
        0.0,
    )
    rgb = np.clip(rgb, 0, 255)
    rgba = np.dstack([rgb, alpha * 255.0]).astype(np.uint8)
    logo = Image.fromarray(rgba, "RGBA")

    # Trim to the tight bounding box of the lettering.
    bbox = logo.getchannel("A").getbbox()
    if bbox:
        logo = logo.crop(bbox)

    # Downscale to native GUI size (LANCZOS keeps the metallic gradient).
    logo = logo.resize((target_w, target_h), Image.Resampling.LANCZOS)

    # The strokes are only 1-2 px wide after downscaling, so nearly every
    # pixel is a partially transparent edge pixel and the lettering washes
    # out. Solidify the coverage with an alpha gamma so the silver reads
    # crisply at native GUI scale while the navy outline stays defined.
    a = np.array(logo).astype(np.float64)
    a[..., 3] = np.clip((a[..., 3] / 255.0) ** 0.65 * 255.0, 0, 255)
    a[..., :3] = np.clip(a[..., :3] * 1.04, 0, 255)
    return Image.fromarray(a.astype(np.uint8), "RGBA")


# --------------------------------------------------------------------------- #
# Inventory sheet (special handling)
# --------------------------------------------------------------------------- #
def build_inventory():
    src = VANILLA / "textures/gui/container/inventory.png"
    img = Image.open(src).convert("RGBA")
    arr = np.array(img)

    # Player preview box: vanilla interior is black (0,0,0) at x 26..76,
    # y 8..77. Recolor it to dark slate; the white right-edge bevel is
    # remapped normally afterwards.
    box = arr[8:78, 26:77]
    black = (box[..., 0] == 0) & (box[..., 1] == 0) & (box[..., 2] == 0)
    box[black, 0], box[black, 1], box[black, 2] = PLAYER_BOX
    arr[8:78, 26:77] = box
    img = Image.fromarray(arr, "RGBA")

    # Icy-blue palette remap (player-box slate is non-grey -> preserved).
    img = remap_greys(img)

    # Paste the A7YZ logo below the crafting area (cleared recipe-book zone).
    # Native GUI position: x 104..163, y 61..79  (59x18).
    logo = extract_logo()
    img.alpha_composite(logo, dest=(104, 61))
    return img


# --------------------------------------------------------------------------- #
# Totem of Undying (blue eyes -- 8 pixels only)
# --------------------------------------------------------------------------- #
def build_totem():
    src = VANILLA / "textures/item/totem_of_undying.png"
    img = Image.open(src).convert("RGBA")
    px = img.load()
    light = (165, 220, 255, 255)   # top-left
    medium = (74, 168, 232, 255)   # top-right & bottom-left
    dark = (33, 112, 192, 255)     # bottom-right
    for x0 in (5, 9):              # left eye, right eye
        px[x0, 5] = light
        px[x0 + 1, 5] = medium
        px[x0, 6] = medium
        px[x0 + 1, 6] = dark
    return img


# --------------------------------------------------------------------------- #
# Recipe-book buttons -> fully transparent (invisible but still clickable)
# --------------------------------------------------------------------------- #
def transparent_button(src: Path) -> Image.Image:
    img = Image.open(src).convert("RGBA")
    arr = np.zeros_like(np.array(img))
    arr[..., 3] = 0
    return Image.fromarray(arr, "RGBA")


# --------------------------------------------------------------------------- #
# Assemble the pack
# --------------------------------------------------------------------------- #
def stage():
    if STAGE.exists():
        shutil.rmtree(STAGE)
    (STAGE / "assets/minecraft/textures").mkdir(parents=True)

    # --- pack.mcmeta (1.21.11 -> resource format 75.0) -------------------- #
    mcmeta = {
        "pack": {
            "min_format": [75, 0],
            "max_format": [75, 0],
            "description": (
                "J7YX 100 Follower Pack - icy-blue Vanilla+ GUI, "
                "A7YZ branding, blue-eyed Totem of Undying (1.21.11)"
            ),
        }
    }
    (STAGE / "pack.mcmeta").write_text(json.dumps(mcmeta, indent=2) + "\n")

    # --- pack.png (image-1.png, unmodified) ------------------------------- #
    shutil.copy2(UPLOADS / "image-1.png", STAGE / "pack.png")

    tex = STAGE / "assets/minecraft/textures"
    vtex = VANILLA / "textures"

    # --- container sheets (all, icy-blue remap) --------------------------- #
    for src in sorted((vtex / "gui/container").rglob("*.png")):
        rel = src.relative_to(vtex)
        dst = tex / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src.name == "inventory.png":
            save_img(build_inventory(), dst)
        else:
            save_img(remap_greys(Image.open(src)), dst)

    # --- slot sprites (grey outlines -> icy blue; item icons preserved) --- #
    for src in sorted((vtex / "gui/sprites/container/slot").glob("*.png")):
        rel = src.relative_to(vtex)
        save_img(remap_greys(Image.open(src)), tex / rel)

    # --- inventory effect background + slot highlights (+ .mcmeta) -------- #
    for src in sorted((vtex / "gui/sprites/container/inventory").glob("*.png")):
        rel = src.relative_to(vtex)
        save_img(remap_greys(Image.open(src)), tex / rel)
        copy_with_mcmeta(src, tex / rel)  # ensures .mcmeta carried over
    for name in ("slot_highlight_back.png", "slot_highlight_front.png"):
        src = vtex / "gui/sprites/container" / name
        if src.exists():
            rel = src.relative_to(vtex)
            save_img(remap_greys(Image.open(src)), tex / rel)
            copy_with_mcmeta(src, tex / rel)

    # --- HUD chrome (hotbar / xp / armor / bars); crosshair stays white --- #
    for src in sorted((vtex / "gui/sprites/hud").rglob("*.png")):
        rel = src.relative_to(vtex)
        if src.name == "crosshair.png":
            copy_with_mcmeta(src, tex / rel)  # pure white, untouched
        else:
            save_img(remap_greys(Image.open(src)), tex / rel)
            copy_with_mcmeta(src, tex / rel)

    # --- recipe-book buttons -> transparent ------------------------------- #
    # The cleared button sits exactly under the A7YZ lettering, so it stays
    # fully functional but invisible (no texture, no hover state).
    rb = tex / "gui/sprites/recipe_book"
    for name in ("button.png", "button_highlighted.png"):
        save_img(transparent_button(vtex / "gui/sprites/recipe_book" / name), rb / name)

    # --- recipe-book panel ------------------------------------------------ #
    # If the now-invisible button is clicked the recipe book opens; recolour
    # its panel too so the theme stays coherent instead of flashing vanilla
    # grey. (The panel itself cannot be disabled by a resource pack.)
    save_remap(vtex / "gui/recipe_book.png", tex / "gui/recipe_book.png")

    # --- static aurora main-menu background (image-2.png) ----------------- #
    bg = tex / "gui/title/background"
    bg.mkdir(parents=True, exist_ok=True)
    shutil.copy2(UPLOADS / "image-2.png", bg / "panorama_overlay.png")

    # --- Totem of Undying (blue eyes) ------------------------------------- #
    item = tex / "item"
    item.mkdir(parents=True, exist_ok=True)
    build_totem().save(item / "totem_of_undying.png")


def zip_pack():
    if ZIP_PATH.exists():
        ZIP_PATH.unlink()
    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as z:
        for path in sorted(STAGE.rglob("*")):
            if path.is_file():
                z.write(path, path.relative_to(STAGE))
    return ZIP_PATH


def previews():
    """Render enlarged previews for visual verification."""
    inv = Image.open(STAGE / "assets/minecraft/textures/gui/container/inventory.png")
    inv.crop((0, 0, 176, 166)).resize((704, 664), Image.Resampling.NEAREST).save(
        PREVIEW / "inventory_4x.png")
    # Logo close-up at 8x (crispness check at native GUI scale).
    inv.crop((98, 55, 170, 85)).resize((576, 240), Image.Resampling.NEAREST).save(
        PREVIEW / "logo_8x.png")
    tot = Image.open(STAGE / "assets/minecraft/textures/item/totem_of_undying.png")
    tot.resize((256, 256), Image.Resampling.NEAREST).save(PREVIEW / "totem_16x.png")
    # Contact sheet of a few container sheets.
    names = ["generic_54.png", "furnace.png", "crafting_table.png",
             "enchanting_table.png", "smithing.png", "beacon.png"]
    sheet = Image.new("RGBA", (256 * 3, 256 * 2), (0, 0, 0, 0))
    for i, n in enumerate(names):
        p = STAGE / f"assets/minecraft/textures/gui/container/{n}"
        if p.exists():
            sheet.alpha_composite(Image.open(p).convert("RGBA"),
                                  ((i % 3) * 256, (i // 3) * 256))
    sheet.resize((768, 512)).save(PREVIEW / "containers.png")
    # HUD contact sheet (hotbar, hearts, xp, food, armor).
    hud_names = ["hotbar.png", "hotbar_selection.png", "experience_bar_background.png",
                 "experience_bar_progress.png", "heart/full.png", "heart/half.png",
                 "heart/container.png", "food_full.png", "food_empty.png",
                 "armor_full.png", "armor_empty.png", "crosshair.png"]
    hud = Image.new("RGBA", (9 * 40, 2 * 40), (20, 20, 26, 255))
    for i, n in enumerate(hud_names):
        p = STAGE / f"assets/minecraft/textures/gui/sprites/hud/{n}"
        if p.exists():
            im = Image.open(p).convert("RGBA")
            w, h = im.size
            sc = min(36 / w, 36 / h)
            im = im.resize((max(1, int(w * sc)), max(1, int(h * sc))),
                           Image.Resampling.NEAREST)
            hud.alpha_composite(im, ((i % 9) * 40 + 2, (i // 9) * 40 + 2))
    hud.resize((720, 160), Image.Resampling.NEAREST).save(PREVIEW / "hud.png")


def main():
    stage()
    z = zip_pack()
    previews()
    files = [str(p.relative_to(STAGE)) for p in sorted(STAGE.rglob("*")) if p.is_file()]
    print(f"Staged {len(files)} files -> {z}")
    print(f"ZIP size: {z.stat().st_size / 1024:.1f} KiB")
    for f in files:
        print("  ", f)


if __name__ == "__main__":
    main()
