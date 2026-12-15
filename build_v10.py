#!/usr/bin/env python3
"""J7YX 200 Special -- build script.

Takes the existing pack build as the base, applies the full purple redesign
and writes a new, directly installable ZIP for Minecraft Java 1.21.11.

    python3 build_v10.py
"""
from __future__ import annotations

import json
import shutil
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image

import purple_blocks as pb
import purple_core as pc
import purple_gui as pg
import purple_items as pi
import purple_models as pm

TEX = pc.STAGE / pc.TEX
ART = pc.REPO / "art"
RESTORE = pc.REPO / "restore/v3"

# textures that must not go through the generic blue -> purple remap because
# they are authored explicitly below
SKIP_PURPLE = {
    "item/golden_apple.png", "item/enchanted_golden_apple.png",
    "item/totem_of_undying.png",
    "misc/enchanted_glint_item.png", "misc/enchanted_glint_armor.png",
    "gui/container/inventory.png",
    "gui/title/background/panorama_overlay.png",
}
BLOCK_REDESIGN = {
    "stone", "smooth_stone", "stone_bricks", "cracked_stone_bricks",
    "chiseled_stone_bricks", "cobblestone", "mossy_cobblestone",
    "mossy_stone_bricks", "deepslate", "deepslate_top", "deepslate_bricks",
    "deepslate_tiles", "cracked_deepslate_bricks", "cracked_deepslate_tiles",
    "chiseled_deepslate", "cobbled_deepslate", "polished_deepslate",
    "obsidian", "glowstone", "bedrock",
}


# --------------------------------------------------------------------------- #
def purpleise_all() -> int:
    """Blue -> purple over every texture, the custom sky included."""
    n = 0
    for p in sorted((pc.STAGE / "assets").rglob("*.png")):
        rel = p.relative_to(TEX).as_posix() if TEX in p.parents else ""
        if rel in SKIP_PURPLE:
            continue
        if rel.startswith("block/") and p.stem in BLOCK_REDESIGN:
            continue
        img = pc.load(p)
        out = pc.purpleise_image(img)
        if not np.array_equal(np.array(img), np.array(out)):
            pc.save_png(out, p)
            n += 1
    return n


def build_blocks() -> None:
    b = TEX / "block"
    pc.save_png(pb.stone(), b / "stone.png")
    pc.save_png(pb.smooth_stone(), b / "smooth_stone.png")
    pc.save_png(pb.deepslate(top=False), b / "deepslate.png")
    pc.save_png(pb.deepslate(top=True), b / "deepslate_top.png")
    pc.save_png(pb.obsidian(), b / "obsidian.png")
    pc.save_png(pb.glowstone(), b / "glowstone.png")

    stone_set = ["stone_bricks", "cracked_stone_bricks", "chiseled_stone_bricks",
                 "cobblestone", "mossy_cobblestone", "mossy_stone_bricks"]
    deep_set = ["deepslate_bricks", "deepslate_tiles", "cracked_deepslate_bricks",
                "cracked_deepslate_tiles", "chiseled_deepslate",
                "cobbled_deepslate", "polished_deepslate"]
    for name in stone_set:
        f = b / f"{name}.png"
        if f.exists():
            pc.save_png(pb.recolour_luma(pc.load(f), pb.STONE_RAMP, gamma=0.95), f)
    for name in deep_set:
        f = b / f"{name}.png"
        if f.exists():
            pc.save_png(pb.recolour_luma(pc.load(f), pb.DEEPSLATE_RAMP, gamma=0.95), f)
    f = b / "bedrock.png"
    if f.exists():
        pc.save_png(pb.recolour_luma(pc.load(f),
                                     [(26, 21, 36), (38, 31, 52), (52, 43, 70),
                                      (70, 58, 92), (92, 78, 118)], gamma=0.55), f)


def build_items(logo: Image.Image) -> None:
    pc.save_png(pi.totem(pc.load(TEX / "item/totem_of_undying.png")),
                TEX / "item/totem_of_undying.png")
    pc.save_png(pi.enchanted_apple(pc.load(TEX / "item/enchanted_golden_apple.png")),
                TEX / "item/enchanted_golden_apple.png")
    # 32-colour palette keeps the glint tiny without visible banding under blur
    gl = pi.glint(128).convert("RGB").quantize(colors=32, method=Image.MEDIANCUT,
                                               dither=Image.NONE)
    for name in ("enchanted_glint_item", "enchanted_glint_armor"):
        pc.save_png(gl, TEX / f"misc/{name}.png")
    crystal = TEX / "entity/end_crystal/end_crystal.png"
    if crystal.exists():
        pc.save_png(pi.end_crystal(pc.load(crystal)), crystal)
    # 3D weapon atlases
    pc.save_png(pm.mace_texture(), TEX / "item/mace_3d.png")
    pc.save_png(pm.trident_texture(), TEX / "item/trident_3d.png")


def build_gui(logo: Image.Image) -> None:
    base = Image.open(RESTORE / "inventory.png").convert("RGBA")
    pc.save_png(pg.inventory_sheet(base, logo), TEX / "gui/container/inventory.png")
    art = Image.open(ART / "home_bg.png")
    overlay = pg.home_overlay(art).convert("RGB")
    # 192-colour palette: visually identical (checked side by side), 60 % smaller
    overlay = overlay.quantize(colors=192, method=Image.MEDIANCUT,
                               dither=Image.FLOYDSTEINBERG)
    pc.save_png(overlay, TEX / "gui/title/background/panorama_overlay.png")
    pc.save_png(pg.pack_cover(logo), pc.STAGE / "pack.png")


def build_models() -> None:
    models = pc.STAGE / "assets/minecraft/models/item"
    items = pc.STAGE / "assets/minecraft/items"
    pc.write_json(models / "mace.json", pm.mace_model())
    pc.write_json(models / "trident.json", pm.trident_model())
    pc.write_json(items / "mace.json", pm.item_definition("minecraft:item/mace"))
    pc.write_json(items / "trident.json", pm.item_definition("minecraft:item/trident"))
    # a thrown trident also uses the 3D model, so the look stays consistent
    pc.write_json(items / "trident_throwing.json",
                  pm.item_definition("minecraft:item/trident"))


def build_particles() -> None:
    """Drop the decorative attack-swipe arc; keep every gameplay particle."""
    clear = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for p in sorted((TEX / "particle").glob("sweep_*.png")):
        pc.save_png(clear, p)


def write_meta() -> None:
    meta = {"pack": {
        "min_format": [75, 0],
        "max_format": [75, 0],
        "description": [
            {"text": "J7YX 200 SPECIAL", "color": "#CC88FF", "bold": True},
            {"text": "\nPurple Void Clean PvP", "color": "#9E9E9E"},
            {"text": "\nMade by ", "color": "#AAAAAA"},
            {"text": "Parsival", "color": "#FF55FF"},
        ],
    }}
    pc.write_json(pc.STAGE / "pack.mcmeta", meta)


def optimise_pngs(root: Path) -> int:
    saved = 0
    for p in sorted(root.rglob("*.png")):
        raw = p.read_bytes()
        img = Image.open(p)
        img.load()
        buf = __import__("io").BytesIO()
        img.save(buf, format="PNG", optimize=True, compress_level=9)
        new = buf.getvalue()
        if len(new) < len(raw):
            check = Image.open(__import__("io").BytesIO(new))
            check.load()
            if np.array_equal(np.array(img.convert("RGBA")), np.array(check.convert("RGBA"))):
                p.write_bytes(new)
                saved += len(raw) - len(new)
    return saved


def make_zip() -> Path:
    if pc.OUT_ZIP.exists():
        pc.OUT_ZIP.unlink()
    files = sorted(p for p in pc.STAGE.rglob("*") if p.is_file())
    with zipfile.ZipFile(pc.OUT_ZIP, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in files:
            z.write(f, f.relative_to(pc.STAGE).as_posix())
    return pc.OUT_ZIP


def main() -> None:
    pc.extract_base()
    remapped = purpleise_all()
    logo = pg.brand_logo(20)
    build_blocks()
    build_items(logo)
    build_gui(logo)
    build_models()
    build_particles()
    write_meta()
    saved = optimise_pngs(pc.STAGE)
    z = make_zip()
    files = sorted(p for p in pc.STAGE.rglob("*") if p.is_file())
    print(f"purple remap : {remapped} textures")
    print(f"png optimise : {saved/1024:.1f} KiB saved (lossless)")
    print(f"files        : {len(files)}")
    print(f"zip          : {z.name}  {z.stat().st_size/1024/1024:.2f} MiB")


if __name__ == "__main__":
    main()
