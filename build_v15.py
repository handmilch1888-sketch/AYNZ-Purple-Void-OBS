#!/usr/bin/env python3
"""J7YX 200 Follower Special -- v15 fix build (base: v14).

  c1_glint     : brighter, whiter, thinner violet glint (item + armor)
  c2_dirt_grass: dirt / coarse dirt / grass side back to a clean warm vanilla base
  c3_stone     : same stone look, a few more subtle grey strokes
  c4_mace      : metallic silver head, stronger lilac grip, in-hand display
  c5_final     : lossless PNG pass + final ZIP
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
BASE = REPO / "J7YX_200_Special_v14_1.21.11.zip"
VAN = Path("/tmp/van15")
STAGE = REPO / "J7YX_200_Special"
OUT = REPO / "J7YX_200_Special_v15_1.21.11.zip"
TEX = STAGE / "assets/minecraft/textures"
TMP = Path("/tmp/cp15")
TMP.mkdir(exist_ok=True)

# silver head ramp (neutral metal, no blue cast)
SILVER = [(92, 94, 102), (140, 142, 150), (186, 188, 196), (222, 224, 230)]
# lilac grip ramp
GRIP = [(74, 38, 106), (104, 56, 150), (150, 96, 196), (184, 128, 220)]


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


def pack_image(rel: str) -> Image.Image:
    with zipfile.ZipFile(BASE) as z:
        return Image.open(io.BytesIO(z.read(rel))).convert("RGBA")


def vanilla(path: Path) -> Image.Image:
    return Image.open(path).convert("RGBA")


# --------------------------------------------------------------------------- #
# c1 -- glint: bright, thin, white-lilac waves
# --------------------------------------------------------------------------- #
def glint(size: int = 128, w: float = 0.105, gain: float = 1.40,
          base=(86, 54, 112), hot=(255, 244, 252)) -> Image.Image:
    u = np.arange(size, dtype=np.float32)[None, :] / size
    v = np.arange(size, dtype=np.float32)[:, None] / size
    s1 = np.sin(2 * np.pi * (2.1 * (u * 0.95 + v * 0.30) + 0.06 * np.sin(2 * np.pi * 2.0 * v)))
    s2 = np.sin(2 * np.pi * (1.35 * (u * 0.30 - v * 0.96) + 0.05 * np.sin(2 * np.pi * 1.3 * u)))
    r1 = np.exp(-(s1 / w) ** 2)
    r2 = 0.50 * np.exp(-(s2 / (w * 1.7)) ** 2)
    i = np.clip((r1 + r2) * gain, 0, 1) ** 0.85
    img = (np.array(base, np.float32)
           + (np.array(hot, np.float32) - np.array(base, np.float32)) * i[..., None])
    return Image.fromarray(img.clip(0, 255).astype(np.uint8), "RGB")


def build_glint() -> None:
    save(glint(128, 0.105, 1.40), TEX / "misc/enchanted_glint_item.png")
    save(glint(128, 0.120, 1.60, hot=(255, 238, 250)),
         TEX / "misc/enchanted_glint_armor.png")
    for n in ("item", "armor"):
        (TEX / f"misc/enchanted_glint_{n}.png.mcmeta").write_text(
            json.dumps({"texture": {"blur": True}}, indent=2) + "\n")
    # 1.21.11 has no enchanted_glint_entity.png -- armour/F5 uses the armor glint


# --------------------------------------------------------------------------- #
# c2 -- dirt and grass: warm, clean, vanilla-based
# --------------------------------------------------------------------------- #
def warm_clean(img: Image.Image, warm=(1.08, 1.00, 0.90), levels: int = 10,
               floor: int = 58, keep_green: bool = False) -> Image.Image:
    """Vanilla sprite, gentle tone snapping, warmer brown, blue pebbles neutralised."""
    a = np.array(img).astype(np.float32)
    rgb = a[..., :3]
    L = luma(rgb)
    snap = np.maximum(np.round(L / levels) * levels, floor)
    scale = np.where(L > 1, snap / np.maximum(L, 1), 1.0)
    out = rgb * scale[..., None] * np.array(warm)
    # no blue/cyan cast and no grey "dots": every pixel is pulled into warm brown
    # (the green cap of the grass side is restored from vanilla right below)
    out[..., 1] = np.minimum(out[..., 1], out[..., 0] * 0.82)
    out[..., 2] = np.minimum(out[..., 2], out[..., 0] * 0.62)
    res = a.copy()
    res[..., :3] = np.clip(out, 0, 255)
    if keep_green:                       # grass side: the green cap stays green
        hsv = np.array([[colorsys.rgb_to_hsv(*(px / 255.0)) for px in row] for row in rgb])
        green = (hsv[..., 0] > 0.15) & (hsv[..., 0] < 0.45) & (hsv[..., 1] > 0.20)
        res[..., :3] = np.where(green[..., None], np.clip(rgb, 0, 255), res[..., :3])
    return Image.fromarray(res.astype(np.uint8), "RGBA")


def build_dirt_grass() -> list[str]:
    jobs = [("dirt", warm_clean(vanilla(VAN / "blk/dirt.png"))),
            ("coarse_dirt", warm_clean(vanilla(VAN / "blk/coarse_dirt.png"))),
            ("grass_block_side", warm_clean(vanilla(VAN / "blk/grass_block_side.png"),
                                            keep_green=True))]
    for name, img in jobs:
        save(img, TEX / f"block/{name}.png")
    # the overlay is the biome-tinted grey strip -> vanilla, only de-noised
    ov = np.array(vanilla(VAN / "blk/grass_block_side_overlay.png")).astype(np.float32)
    m = ov[..., 3] > 0
    g = 0.299 * ov[..., 0] + 0.587 * ov[..., 1] + 0.114 * ov[..., 2]
    q = np.round(np.where(m, g, 0) / 6) * 6
    ov[..., 0] = ov[..., 1] = ov[..., 2] = q
    save(Image.fromarray(np.clip(ov, 0, 255).astype(np.uint8), "RGBA"),
         TEX / "block/grass_block_side_overlay.png")
    return [n for n, _ in jobs] + ["grass_block_side_overlay"]


# --------------------------------------------------------------------------- #
# c3 -- stone: same base, a few more subtle strokes
# --------------------------------------------------------------------------- #
def build_stone() -> Image.Image:
    im = pack_image("assets/minecraft/textures/block/stone.png")
    a = np.array(im).astype(np.uint8)
    base = tuple(int(v) for v in a[0, 0, :3])
    light = (214, 214, 214)
    dark = (198, 198, 198)
    shade = (190, 190, 190)
    # new short strokes, each with the same 1-px shadow row as the existing style
    strokes = [(2, 6, 4, light), (6, 12, 5, dark), (10, 3, 4, light),
               (13, 9, 4, dark), (4, 11, 4, light)]
    for (x0, y0, n, c) in strokes:
        room = True
        for k in range(n):
            if tuple(a[y0, (x0 + k) % 16, :3]) != base:
                room = False
        if not room:
            continue
        for k in range(n):
            a[y0, (x0 + k) % 16, 0:3] = c
        for k in range(n):
            x, y = (x0 + k) % 16, (y0 + 1) % 16
            if tuple(a[y, x, :3]) == base:
                a[y, x, 0:3] = shade
    return Image.fromarray(a, "RGBA")


# --------------------------------------------------------------------------- #
# c4 -- mace: silver metallic head, stronger lilac grip, bigger in hand
# --------------------------------------------------------------------------- #
def build_mace_tex() -> Image.Image:
    a = np.array(vanilla(VAN / "mace.png")).astype(np.float32)
    h, w = a.shape[:2]
    vis = a[..., 3] > 8
    L = luma(a)
    # grip = the diagonal band in the lower-left half of the sprite
    grip = np.zeros((h, w), bool)
    for t in np.linspace(0, 1, 90):
        x, y = 0.6 + t * 7.0, 14.6 - t * 7.0
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                xx, yy = int(round(x + dx)), int(round(y + dy))
                if 0 <= xx < w and 0 <= yy < h:
                    grip[yy, xx] = True
    grip &= vis
    # thicker grip: one extra pixel down-right wherever it is still transparent
    thick = set(map(tuple, np.argwhere(grip)))
    for (y, x) in list(thick):
        for (dy, dx) in ((1, 0), (0, 1)):
            yy, xx = y + dy, x + dx
            if 0 <= yy < h and 0 <= xx < w and not vis[yy, xx] and grip[y, x]:
                thick.add((yy, xx))
    out = np.zeros((h, w, 4), np.uint8)
    head = vis & ~grip
    hl = L[head]
    lo, hi = hl.min(), hl.max()
    for (y, x) in map(tuple, np.argwhere(head)):
        t = np.clip((L[y, x] - lo) / max(1e-6, hi - lo), 0, 1) ** 0.75
        c = SILVER[int(round(t * (len(SILVER) - 1)))]
        out[y, x] = (*c, 255)
    gl = L[grip]
    glo, ghi = gl.min(), gl.max()
    for (y, x) in map(tuple, np.argwhere(grip)):
        t = np.clip((L[y, x] - glo) / max(1e-6, ghi - glo), 0, 1) ** 0.7
        c = GRIP[int(round(t * (len(GRIP) - 1)))]
        out[y, x] = (*c, 255)
    for (y, x) in thick:                      # added pixels: mid lilac
        if out[y, x, 3] == 0:
            out[y, x] = (*GRIP[1], 255)
    return Image.fromarray(out, "RGBA")


MACE_MODEL = {
    "parent": "minecraft:item/handheld_mace",
    "display": {
        "thirdperson_righthand": {"rotation": [0, -90, 55],
                                  "translation": [0, 4.0, 1], "scale": [1.15, 1.15, 1.15]},
        "thirdperson_lefthand": {"rotation": [0, 90, -55],
                                 "translation": [0, 4.0, 1], "scale": [1.15, 1.15, 1.15]},
        "firstperson_righthand": {"rotation": [0, -90, 25],
                                  "translation": [0, 3, 0.8], "scale": [1.0, 1.0, 1.0]},
        "firstperson_lefthand": {"rotation": [0, 90, -25],
                                 "translation": [0, 3, 0.8], "scale": [1.0, 1.0, 1.0]},
        "gui": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [1, 1, 1]},
    },
}


def build_mace() -> None:
    save(build_mace_tex(), TEX / "item/mace.png")
    p = STAGE / "assets/minecraft/models/item/mace.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(MACE_MODEL, indent=2) + "\n")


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

    build_glint()
    checkpoint("c1_glint")

    changed = build_dirt_grass()
    print(f"    dirt/grass rebuilt: {', '.join(changed)}")
    checkpoint("c2_dirt_grass")

    save(build_stone(), TEX / "block/stone.png")
    checkpoint("c3_stone")

    build_mace()
    checkpoint("c4_mace")

    saved = optimise(STAGE)
    if OUT.exists():
        OUT.unlink()
    files = sorted(f for f in STAGE.rglob("*") if f.is_file())
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in files:
            z.write(f, f.relative_to(STAGE).as_posix())
    checkpoint("c5_final")
    print(f"optimise {saved/1024:.1f} KiB | files {len(files)} | "
          f"zip {OUT.stat().st_size/1024/1024:.2f} MiB")


if __name__ == "__main__":
    main()
