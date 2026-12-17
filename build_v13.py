#!/usr/bin/env python3
"""J7YX 200 Follower Special -- v13 fix & polish build.

Starts from the shipped v12 ZIP and applies:

  c1_branding_home       : J7YX title wordmark removed (vanilla logo back),
                           cloud background untouched
  c2_items_mace_trident  : mace clearly lilac (body + grip),
                           trident = vanilla sprite, white prongs, purple shaft,
                           animation + in-hand display override removed
  c3_blastprot           : CIT-Resewn package for Blast Protection armour
                           (assets prepared, mod still required)
  c4_blocks_deepslate    : deepslate family + stone family + bedrock + mossy
                           back to neutral grey with a clean, denoised overlay
  c5_glowstone           : vanilla glowstone structure in pink-lilac
  c6_final               : lossless PNG pass + final ZIP
"""
from __future__ import annotations

import io
import json
import shutil
import zipfile
from pathlib import Path

import numpy as np
import colorsys
from PIL import Image

REPO = Path(__file__).resolve().parent
BASE = REPO / "J7YX_200_Special_v12_1.21.11.zip"
VAN = Path("/tmp/van13")                       # vanilla 1.21.11 references
STAGE = REPO / "J7YX_200_Special"
OUT = REPO / "J7YX_200_Special_v13_1.21.11.zip"
CIT_OUT = REPO / "J7YX_BlastProtection_CIT_1.21.11.zip"
TEX = STAGE / "assets/minecraft/textures"
TMP = Path("/tmp/cp13")
TMP.mkdir(exist_ok=True)

# violet family (no blue, no cyan)
DEEP = (46, 22, 66)
P2 = (74, 38, 106)
P3 = (104, 56, 150)
LIL = (150, 96, 196)
LIL2 = (184, 128, 220)
PALE = (218, 182, 242)

WHITE = (238, 236, 242)
GREY_L = (198, 198, 206)
GREY_M = (160, 160, 170)
GREY_D = (120, 120, 132)


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #
def save(img: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path)


def checkpoint(name: str) -> None:
    p = TMP / f"{name}.zip"
    files = sorted(f for f in STAGE.rglob("*") if f.is_file())
    with zipfile.ZipFile(p, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for f in files:
            z.write(f, f.relative_to(STAGE).as_posix())
    print(f"  checkpoint {p.name}: {len(files)} files, {p.stat().st_size/1024:.0f} KiB")


def drop(rel: str) -> None:
    p = STAGE / rel
    if p.exists():
        p.unlink()
        print(f"    removed {rel}")


def luma(a: np.ndarray) -> np.ndarray:
    return 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]


def periodic_median(v: np.ndarray, passes: int = 1) -> np.ndarray:
    """3x3 median with wrap-around, so 16x16 tiles stay seamless."""
    out = v
    for _ in range(passes):
        st = np.stack([np.roll(np.roll(out, k, 0), l, 1)
                       for k in (-1, 0, 1) for l in (-1, 0, 1)], 0)
        out = np.median(st, 0)
    return out


def vanilla_block(name: str) -> Image.Image:
    return Image.open(VAN / f"{name}.png").convert("RGBA")


# --------------------------------------------------------------------------- #
# c1 -- title screen: background stays, J7YX overlay goes
# --------------------------------------------------------------------------- #
def build_home() -> None:
    # the vanilla wordmark (gui/title/minecraft.png) comes back by removing the
    # override; panorama_overlay.png is not touched at all
    drop("assets/minecraft/textures/gui/title/minecraft.png")
    ov = TEX / "gui/title/background/panorama_overlay.png"
    print(f"    background kept: {ov.name} ({ov.stat().st_size} B)")


# --------------------------------------------------------------------------- #
# c2 -- mace and trident
# --------------------------------------------------------------------------- #
def handle_mask(shape) -> np.ndarray:
    """Diagonal grip of the vanilla 16x16 mace (bottom-left -> centre)."""
    h, w = shape[:2]
    m = np.zeros((h, w), bool)
    for t in np.linspace(0, 1, 60):
        x, y = 1 + t * 7.2, 14 - t * 6.2
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                xx, yy = int(round(x + dx)), int(round(y + dy))
                if 0 <= xx < w and 0 <= yy < h:
                    m[yy, xx] = True
    return m


def build_mace() -> Image.Image:
    """Vanilla silhouette; body clearly lilac, grip clearly purple."""
    a = np.array(Image.open(VAN / "item/mace.png").convert("RGBA")).astype(np.float32)
    vis = a[..., 3] > 8
    lum = np.clip(luma(a) * 1.48, 0, 255)
    grip = handle_mask(a.shape)
    out = a.copy()
    ramps = ((vis & ~grip, [P3, LIL, LIL2, PALE]),
             (vis & grip, [DEEP, P2, P3, LIL]))
    for mask, ramp in ramps:
        if not mask.any():
            continue
        lo, hi = lum[mask].min(), lum[mask].max()
        t = np.clip((lum - lo) / max(1e-6, hi - lo), 0, 1) ** 0.62
        idx = np.clip(np.round(t * (len(ramp) - 1)).astype(int), 0, len(ramp) - 1)
        lut = np.array([[r, g, b, 255] for (r, g, b) in ramp], np.uint8)
        out[mask] = lut[idx][mask]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")


def build_trident() -> Image.Image:
    """Vanilla 16x16 sprite untouched except the teal shaft -> purple."""
    a = np.array(Image.open(VAN / "item/trident.png").convert("RGBA")).astype(np.float32)
    out = a.copy()
    changed = 0
    for y in range(a.shape[0]):
        for x in range(a.shape[1]):
            if a[y, x, 3] <= 8:
                continue
            hh, ss, vv = colorsys.rgb_to_hsv(*(a[y, x, :3] / 255.0))
            if ss > 0.10 and 0.30 < hh < 0.62:          # the teal shaft
                r, g, b = colorsys.hsv_to_rgb(0.775, min(1.0, ss * 0.95),
                                              min(1.0, vv * 1.05))
                out[y, x, :3] = [r * 255, g * 255, b * 255]
                changed += 1
    print(f"    trident shaft pixels recoloured: {changed}")
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")


def build_items() -> None:
    save(build_mace(), TEX / "item/mace.png")
    save(build_trident(), TEX / "item/trident.png")
    # vanilla sprite -> no animation sheet, no in-hand display override
    drop("assets/minecraft/textures/item/trident.png.mcmeta")
    drop("assets/minecraft/models/item/trident_in_hand.json")


# --------------------------------------------------------------------------- #
# c4 -- blocks: vanilla structure, clean neutral grey
# --------------------------------------------------------------------------- #
DEEPSLATE = ["deepslate", "deepslate_top", "cobbled_deepslate", "polished_deepslate",
             "deepslate_bricks", "deepslate_tiles", "cracked_deepslate_bricks",
             "cracked_deepslate_tiles", "chiseled_deepslate"]

STONE_LIGHT = {"cobblestone": 180, "stone_bricks": 186, "cracked_stone_bricks": 186,
               "chiseled_stone_bricks": 186, "smooth_stone": 196}


def clean_grey(name: str, target_lum: float | None, levels: int = 5,
               keep_green: bool = False) -> Image.Image:
    """Vanilla shape/edges, single-pixel noise removed, neutral grey tones."""
    a = np.array(vanilla_block(name)).astype(np.float32)
    rgb = a[..., :3]
    m = a[..., 3] > 0
    g = periodic_median(luma(a), 1)
    if target_lum is not None:
        g = g * (target_lum / max(1e-6, g[m].mean()))
    lo, hi = g[m].min(), g[m].max()
    step = (hi - lo) / max(1, levels - 1)
    q = np.clip(np.round((g - lo) / max(1e-6, step)) * step + lo, 0, 255)
    out = a.copy()
    out[..., 0] = out[..., 1] = out[..., 2] = q
    if keep_green:                              # moss keeps its vanilla green
        hsv = np.array([[colorsys.rgb_to_hsv(*(px / 255.0)) for px in row] for row in rgb])
        moss = (hsv[..., 0] > 0.18) & (hsv[..., 0] < 0.45) & (hsv[..., 1] > 0.15)
        out[..., :3] = np.where(moss[..., None], rgb, out[..., :3])
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")


def build_blocks() -> list[str]:
    touched = []
    for name in DEEPSLATE:                      # keep vanilla darkness
        save(clean_grey(name, None), TEX / f"block/{name}.png")
        touched.append(name)
    for name, lum in STONE_LIGHT.items():
        save(clean_grey(name, lum), TEX / f"block/{name}.png")
        touched.append(name)
    save(clean_grey("bedrock", None, levels=6), TEX / "block/bedrock.png")
    touched.append("bedrock")
    for name in ("mossy_cobblestone", "mossy_stone_bricks"):
        save(clean_grey(name, 165, keep_green=True), TEX / f"block/{name}.png")
        touched.append(name)
    return touched


# --------------------------------------------------------------------------- #
# c5 -- glowstone: vanilla chunk structure, pink-lilac palette
# --------------------------------------------------------------------------- #
def build_glowstone() -> Image.Image:
    a = np.array(vanilla_block("glowstone")).astype(np.float32)
    out = a.copy()
    for y in range(a.shape[0]):
        for x in range(a.shape[1]):
            if a[y, x, 3] <= 0:
                continue
            hh, ss, vv = colorsys.rgb_to_hsv(*(a[y, x, :3] / 255.0))
            if ss > 0.06:                        # the golden clusters
                hh, ss, vv = 0.87, min(1.0, ss * 0.52), min(1.0, vv * 1.15)
            r, g, b = colorsys.hsv_to_rgb(hh, ss, vv)
            out[y, x, :3] = [r * 255, g * 255, b * 255]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")


# --------------------------------------------------------------------------- #
# c3 -- Blast Protection CIT package (mod still required)
# --------------------------------------------------------------------------- #
SLOTS = {"helmet": ("humanoid", "layer_1"),
         "chestplate": ("humanoid", "layer_1"),
         "boots": ("humanoid", "layer_1"),
         "leggings": ("humanoid_leggings", "layer_2")}
MATERIALS = ["leather", "chainmail", "iron", "gold", "diamond", "netherite", "turtle_scute"]


def red_variant(src: Path) -> Image.Image:
    a = np.array(Image.open(src).convert("RGBA")).astype(np.float32)
    lum = np.clip((0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]) / 255.0 * 1.35, 0, 1)
    out = a.copy()
    out[..., 0] = np.clip(0.42 + 0.58 * lum, 0, 1) * 255
    out[..., 1] = np.clip(0.04 + 0.13 * lum, 0, 1) * 255
    out[..., 2] = np.clip(0.04 + 0.11 * lum, 0, 1) * 255
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")


def build_cit() -> None:
    root = REPO / "extras/cit_resewn"
    if root.exists():
        shutil.rmtree(root)
    cit = root / "optional_pack/assets/minecraft/optifine/cit/blast_protection"
    tdir = root / "optional_pack/assets/minecraft/textures/citresewn/cit"
    cit.mkdir(parents=True, exist_ok=True)
    tdir.mkdir(parents=True, exist_ok=True)

    # red textures: one body set + one leggings set, per material, in the naming
    # variants CIT Resewn understands (plain + _layer_1/_layer_2)
    for material in MATERIALS:
        for folder, suffix in (("humanoid", "layer_1"), ("humanoid_leggings", "layer_2")):
            src = VAN / f"gear_{folder}_{material}.png"
            if not src.exists():
                continue
            red = red_variant(src)
            base = f"blast_{material}"
            save(red, tdir / f"{base}.png")
            save(red, tdir / f"{base}_{suffix}.png")

    for slot, (folder, layer) in SLOTS.items():
        lines = [
            "# J7YX 200 Follower Special -- Blast Protection = full red armour",
            "# needs CIT Resewn (+ optional 'Show me your blast protection'), see README",
            "type=armor",
            "items=" + " ".join(f"{m}_{slot}" for m in MATERIALS if m != "turtle_scute" or slot == "helmet"),
            f"texture=blast_iron",
            "# CIT Rules: any of these matches when the enchantment is written into the name/lore",
            "nbt.display.Name=ipattern:*Blast Protection*",
            "nbt.display.Lore.*=ipattern:*Blast Protection*",
            "nbt.components.\"minecraft:custom_name\"=ipattern:*Blast Protection*",
            "# fallback for CIT builds that can read component data directly:",
            "# nbt.components.\"minecraft:enchantments\".levels.\"minecraft:blast_protection\"=1-255",
        ]
        (cit / f"blast_{slot}.properties").write_text("\n".join(lines) + "\n")
        # per-material variants (drop-in replacements, same predicate)
        for material in MATERIALS:
            if not (tdir / f"blast_{material}.png").exists():
                continue
            text = "\n".join(lines).replace("texture=blast_iron", f"texture=blast_{material}")
            (cit / f"blast_{slot}_{material}.properties").write_text(text + "\n")

    print(f"    CIT package: {len(list(root.rglob('*.properties')))} .properties, "
          f"{len(list(tdir.iterdir()))} textures")

    # ready-to-install second pack (put ABOVE the main pack in the pack list)
    if CIT_OUT.exists():
        CIT_OUT.unlink()
    files = sorted(f for f in (root / "optional_pack").rglob("*") if f.is_file())
    with zipfile.ZipFile(CIT_OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr("pack.mcmeta", json.dumps({"pack": {
            "min_format": [75, 0], "max_format": [75, 0],
            "description": "J7YX Blast Protection (CIT) -- needs CIT Resewn"}}, indent=2) + "\n")
        for f in files:
            z.write(f, f.relative_to(root / "optional_pack").as_posix())
    print(f"    {CIT_OUT.name}: {CIT_OUT.stat().st_size} B, {len(files)+1} entries")


# --------------------------------------------------------------------------- #
# assembly
# --------------------------------------------------------------------------- #
def optimise(root: Path) -> int:
    saved = 0
    for p in sorted(root.rglob("*.png")):
        raw = p.read_bytes()
        img = Image.open(p)
        img.load()
        buf = io.BytesIO()
        img.save(buf, format="PNG", optimize=True, compress_level=9)
        new = buf.getvalue()
        if len(new) < len(raw):
            chk = Image.open(io.BytesIO(new))
            chk.load()
            if np.array_equal(np.array(img.convert("RGBA")), np.array(chk.convert("RGBA"))):
                p.write_bytes(new)
                saved += len(raw) - len(new)
    return saved


def main() -> None:
    if STAGE.exists():
        shutil.rmtree(STAGE)
    STAGE.mkdir(parents=True)
    with zipfile.ZipFile(BASE) as z:
        z.extractall(STAGE)
    print(f"base: {BASE.name}")

    build_home()
    checkpoint("c1_branding_home")

    build_items()
    checkpoint("c2_items_mace_trident")

    build_cit()
    checkpoint("c3_blastprot")

    touched = build_blocks()
    print(f"    blocks rebuilt: {len(touched)}")
    checkpoint("c4_blocks_deepslate_audit")

    save(build_glowstone(), TEX / "block/glowstone.png")
    checkpoint("c5_glowstone")

    saved = optimise(STAGE)
    if OUT.exists():
        OUT.unlink()
    files = sorted(f for f in STAGE.rglob("*") if f.is_file())
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in files:
            z.write(f, f.relative_to(STAGE).as_posix())
    checkpoint("c6_final")
    print(f"optimise {saved/1024:.1f} KiB | files {len(files)} | "
          f"zip {OUT.stat().st_size/1024/1024:.2f} MiB")


if __name__ == "__main__":
    main()
