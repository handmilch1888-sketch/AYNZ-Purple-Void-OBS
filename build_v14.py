#!/usr/bin/env python3
"""J7YX 200 Follower Special -- v14 fix build (base: v13).

  c1_trident      : solid lilac 3D texture (textures/entity/trident.png),
                    hotbar/inventory sprite untouched
  c2_mace         : one clean lilac ramp -> the dark "arrow" wedge is gone,
                    model/item definition stay 100 % vanilla
  c3_glint        : new thin, bright, wavy violet glint (item + armor)
  c4_blocks       : remaining noisy blocks rebuilt from vanilla + clean overlay
  c5_blast_removed: Blast Protection CIT package deleted everywhere
  c6_final        : lossless PNG pass + final ZIP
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
BASE = REPO / "J7YX_200_Special_v13_1.21.11.zip"
VAN = Path("/tmp/van14")
STAGE = REPO / "J7YX_200_Special"
OUT = REPO / "J7YX_200_Special_v14_1.21.11.zip"
TEX = STAGE / "assets/minecraft/textures"
TMP = Path("/tmp/cp14")
TMP.mkdir(exist_ok=True)

P2 = (74, 38, 106)
P3 = (104, 56, 150)
LIL = (150, 96, 196)
LIL2 = (184, 128, 220)
PALE = (218, 182, 242)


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


def luma(a: np.ndarray) -> np.ndarray:
    return 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]


# --------------------------------------------------------------------------- #
# c1 -- trident in hand
# --------------------------------------------------------------------------- #
def build_trident_entity() -> Image.Image:
    """Vanilla 3D UV texture -> solid lilac, bright clean tips, no transparency.

    The hotbar/inventory sprite (textures/item/trident.png) is not touched.
    """
    a = np.array(Image.open(VAN / "entity_trident.png").convert("RGBA")).astype(np.float32)
    h, w = a.shape[:2]
    out = a.copy()
    forced = 0
    for y in range(h):
        for x in range(w):
            al = a[y, x, 3]
            if al <= 0:
                continue
            r, g, b = a[y, x, :3] / 255.0
            hh, ss, vv = colorsys.rgb_to_hsv(r, g, b)
            if ss > 0.06:                       # teal body -> lilac
                r, g, b = colorsys.hsv_to_rgb(0.78, min(1.0, ss * 1.30), min(1.0, vv * 1.04))
                out[y, x, :3] = [r * 255, g * 255, b * 255]
            else:                               # bright metal tips stay bright
                v = 0.299 * a[y, x, 0] + 0.587 * a[y, x, 1] + 0.114 * a[y, x, 2]
                out[y, x, :3] = [min(255, v * 1.00 + 16),
                                 min(255, v * 0.93 + 8),
                                 min(255, v * 1.00 + 22)]
            if al < 255:                        # no glassy, semi-transparent look
                out[y, x, 3] = 255
                forced += 1
    print(f"    entity/trident.png: alpha forced opaque on {forced} px")
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")


# --------------------------------------------------------------------------- #
# c2 -- mace
# --------------------------------------------------------------------------- #
def build_mace() -> Image.Image:
    """Single lilac ramp over the vanilla sprite: no dark collar wedge left.

    Model, item definition and display transforms are pure vanilla (nothing is
    shipped for them), so only the texture is responsible for the shape read.
    """
    a = np.array(Image.open(VAN / "item_mace.png").convert("RGBA")).astype(np.float32)
    vis = a[..., 3] > 8
    L = np.clip(luma(a) * 1.45, 0, 255)
    lo, hi = L[vis].min(), L[vis].max()
    t = np.clip((L - lo) / max(1e-6, hi - lo), 0, 1) ** 0.62
    ramp = [P3, LIL, LIL2, PALE]
    idx = np.clip(np.round(t * (len(ramp) - 1)).astype(int), 0, len(ramp) - 1)
    lut = np.array([[r, g, b, 255] for (r, g, b) in ramp], np.uint8)
    out = a.copy()
    out[vis] = lut[idx][vis]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")


# --------------------------------------------------------------------------- #
# c3 -- glint
# --------------------------------------------------------------------------- #
def glint(size: int = 128, w: float = 0.17, gain: float = 1.15,
          base=(40, 20, 58), hot=(236, 208, 252)) -> Image.Image:
    """Thin, clear, wavy violet lines that tile exactly."""
    u = np.arange(size, dtype=np.float32)[None, :] / size
    v = np.arange(size, dtype=np.float32)[:, None] / size
    s1 = np.sin(2 * np.pi * (2.1 * (u * 0.95 + v * 0.30) + 0.06 * np.sin(2 * np.pi * 2.0 * v)))
    s2 = np.sin(2 * np.pi * (1.35 * (u * 0.30 - v * 0.96) + 0.05 * np.sin(2 * np.pi * 1.3 * u)))
    r1 = np.exp(-(s1 / w) ** 2)
    r2 = 0.45 * np.exp(-(s2 / (w * 1.6)) ** 2)
    i = np.clip((r1 + r2) * gain, 0, 1) ** 0.9
    img = (np.array(base, np.float32)
           + (np.array(hot, np.float32) - np.array(base, np.float32)) * i[..., None])
    return Image.fromarray(img.clip(0, 255).astype(np.uint8), "RGB")


def build_glint() -> None:
    save(glint(128, 0.17, 1.15), TEX / "misc/enchanted_glint_item.png")
    save(glint(128, 0.20, 1.45, hot=(242, 220, 254)),
         TEX / "misc/enchanted_glint_armor.png")
    for n in ("item", "armor"):
        p = TEX / f"misc/enchanted_glint_{n}.png.mcmeta"
        p.write_text(json.dumps({"texture": {"blur": True}}, indent=2) + "\n")


# --------------------------------------------------------------------------- #
# c4 -- blocks: vanilla base + clean smooth overlay
# --------------------------------------------------------------------------- #
def periodic_median(v: np.ndarray, passes: int = 1) -> np.ndarray:
    out = v
    for _ in range(passes):
        st = np.stack([np.roll(np.roll(out, k, 0), l, 1)
                       for k in (-1, 0, 1) for l in (-1, 0, 1)], 0)
        out = np.median(st, 0)
    return out


def clean_block(name: str, levels: int = 7) -> Image.Image:
    """Vanilla sprite -> same colours, less pixel noise, softer steps."""
    a = np.array(Image.open(VAN / f"blk/{name}.png").convert("RGBA")).astype(np.float32)
    rgb = a[..., :3]
    m = a[..., 3] > 0
    out = a.copy()
    for c in range(3):                       # smooth each channel, keep the hue
        ch = periodic_median(rgb[..., c], 1)
        lo, hi = ch[m].min(), ch[m].max()
        step = (hi - lo) / max(1, levels - 1)
        q = np.clip(np.round((ch - lo) / max(1e-6, step)) * step + lo, 0, 255)
        out[..., c] = q
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")


SMOOTH_BLOCKS = ["dirt", "coarse_dirt", "grass_block_side", "grass_block_side_overlay"]


def build_blocks() -> None:
    for name in SMOOTH_BLOCKS:
        save(clean_block(name), TEX / f"block/{name}.png")
    print(f"    smoothed from vanilla: {', '.join(SMOOTH_BLOCKS)}")


# --------------------------------------------------------------------------- #
# c5 -- remove Blast Protection for good
# --------------------------------------------------------------------------- #
def remove_blast_protection() -> None:
    removed = []
    for p in (REPO / "extras/cit_resewn", REPO / "J7YX_BlastProtection_CIT_1.21.11.zip"):
        if p.exists():
            shutil.rmtree(p) if p.is_dir() else p.unlink()
            removed.append(p.name)
    hits = [f for f in STAGE.rglob("*")
            if f.is_file() and any(k in f.as_posix().lower()
                                   for k in ("cit/", "citresewn", "blast_protection"))]
    for f in hits:
        f.unlink()
    print(f"    removed outside pack: {removed or 'nothing'} | left in pack: {len(hits)}")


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

    save(build_trident_entity(), TEX / "entity/trident.png")
    checkpoint("c1_trident")

    save(build_mace(), TEX / "item/mace.png")
    checkpoint("c2_mace")

    build_glint()
    checkpoint("c3_glint")

    build_blocks()
    checkpoint("c4_blocks")

    remove_blast_protection()
    checkpoint("c5_blast_removed")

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
