#!/usr/bin/env python3
"""J7YX 200 Follower Special -- v12 delta build.

Works on the shipped v11 ZIP (J7YX_200_Special_1.21.11.zip) and applies the
15-point "Komplett-Fix" order:

  c1_textures : stone, elytra, trident icon/mcmeta, mace icon, vanilla apple
  c2_sky      : broken 3x2 sky atlas removed, vanilla-safe purple clouds
  c3_models   : mace + trident overrides removed, vanilla proportions,
                trident smaller in hand, apple display reset
  c4_branding : pack.mcmeta, cover 1:1, title background + J7YX logo
  c5_final    : transparent particles, stronger glint, shield-break OGG,
                lossless PNG optimisation, final ZIP
"""
from __future__ import annotations

import io
import json
import shutil
import wave
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

REPO = Path(__file__).resolve().parent
BASE = REPO / "J7YX_200_Special_1.21.11.zip"        # v11, shipped
UP = Path("/tmp/arena-coding-uploads")
VAN = Path("/tmp/van12")                             # vanilla 1.21.11 references
STAGE = REPO / "J7YX_200_Special"
OUT = REPO / "J7YX_200_Special_v12_1.21.11.zip"
TEX = STAGE / "assets/minecraft/textures"
TMP = Path("/tmp/cp12")
TMP.mkdir(exist_ok=True)
(VAN).mkdir(exist_ok=True)

# strict violet family -- no blue, no cyan, exact neutral greys
DEEP_VIOLET = (58, 30, 84)
VIOLET = (104, 54, 150)
LILAC = (156, 100, 200)
PINK_LILAC = (198, 136, 226)
PALE_LILAC = (226, 194, 244)
SILVER_LIGHT = (214, 214, 220)
SILVER = (176, 176, 186)
SILVER_DARK = (126, 126, 138)
SILVER_DEEP = (86, 86, 98)

PURPLE_RAMP = [DEEP_VIOLET, VIOLET, LILAC, PINK_LILAC, PALE_LILAC]
SILVER_RAMP = [SILVER_DEEP, SILVER_DARK, SILVER, SILVER_LIGHT]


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


def drop(path: Path) -> bool:
    """Remove a stage file if it is there; return True when it was removed."""
    p = STAGE / path
    if p.exists():
        p.unlink()
        print(f"    removed {path}")
        return True
    return False


def write_json(path: Path, data: dict) -> None:
    p = STAGE / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=2) + "\n")


def load_van(name: str) -> Image.Image:
    return Image.open(VAN / name).convert("RGBA")


# --------------------------------------------------------------------------- #
# helpers: luminance ramps (shape of the vanilla sprite is always kept)
# --------------------------------------------------------------------------- #
def _luma(a: np.ndarray) -> np.ndarray:
    return 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]


def ramp_by_luma(img: Image.Image, ramp: list[tuple[int, int, int]],
                 lo: float | None = None, hi: float | None = None) -> Image.Image:
    """Repaint a sprite with `ramp` (dark -> light) using its own luminance."""
    a = np.array(img.convert("RGBA")).astype(np.float32)
    lum = _luma(a)
    vis = a[..., 3] > 8
    if not vis.any():
        return img
    l0 = lo if lo is not None else float(lum[vis].min())
    l1 = hi if hi is not None else float(lum[vis].max())
    t = np.clip((lum - l0) / max(1e-6, (l1 - l0)), 0, 1)
    idx = np.round(t * (len(ramp) - 1)).astype(int)
    lut = np.array([[r, g, b, 255] for (r, g, b) in ramp], np.uint8)
    out = lut[idx.reshape(-1)].reshape(a.shape).astype(np.uint8)
    out[..., 3] = a[..., 3].astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def ups(img: Image.Image, f: int = 16) -> Image.Image:
    return img.resize((img.width * f, img.height * f), Image.NEAREST)


# --------------------------------------------------------------------------- #
# 1 -- textures
# --------------------------------------------------------------------------- #
def build_stone() -> Image.Image:
    """Neutral grey, several light tones, a few thick 4-5 px strokes, tileable."""
    tones = [(190, 190, 190), (199, 199, 199), (206, 206, 206),
             (214, 214, 214), (222, 222, 222)]
    a = np.zeros((16, 16, 4), np.uint8)
    a[..., 3] = 255
    a[:, :, 0:3] = tones[2]
    strokes = [(1, 3, 4, tones[3]), (7, 11, 5, tones[1]), (12, 6, 4, tones[3]),
               (3, 14, 4, tones[1]), (9, 1, 4, tones[3]), (5, 8, 5, tones[1]),
               (14, 12, 4, tones[3])]
    for (x0, y0, n, c) in strokes:            # the strokes wrap around the tile
        for k in range(n):
            a[y0, (x0 + k) % 16, 0:3] = c
    for (x0, y0, n, c) in strokes:            # one-tone shadow row -> depth
        for k in range(n):
            x, y = (x0 + k) % 16, (y0 + 1) % 16
            if tuple(a[y, x, 0:3]) == tones[2]:
                a[y, x, 0:3] = tones[0]
    return Image.fromarray(a, "RGBA")


def build_elytra_item(src: Image.Image) -> Image.Image:
    """Keep the silhouette, shade it as clean lilac/pink wings (no blue)."""
    m = np.array(src.convert("RGBA"))[..., 3] > 8
    h, w = m.shape

    def edge_dist() -> np.ndarray:
        d = np.full(m.shape, 9, int)
        for y in range(h):
            for x in range(w):
                if not m[y, x]:
                    continue
                k = 1
                while k < 4 and all(0 <= y + dy < h and 0 <= x + dx < w and m[y + dy, x + dx]
                                    for dy, dx in ((k, 0), (-k, 0), (0, k), (0, -k))):
                    k += 1
                d[y, x] = k
        return d

    d = edge_dist()

    def lerp(c0, c1, t):
        return tuple(int(round(c0[i] + (c1[i] - c0[i]) * t)) for i in range(3))

    out = np.zeros((h, w, 4), np.uint8)
    for y in range(h):
        for x in range(w):
            if not m[y, x]:
                continue
            t = y / max(1, h - 1)
            c = lerp(LILAC, VIOLET, t)
            if t < 0.18:
                c = PALE_LILAC
            elif t < 0.42:
                c = PINK_LILAC
            if d[y, x] == 1:
                c = DEEP_VIOLET
            elif d[y, x] == 2 and t > 0.4:
                c = VIOLET
            out[y, x] = (*c, 255)
    return Image.fromarray(out, "RGBA")


def build_elytra_wings() -> Image.Image:
    """3D wing texture (64x32) -> lilac/pink, no blue, pattern preserved."""
    base = load_van("v_entity_equipment_wings_elytra.png")
    return ramp_by_luma(base, [DEEP_VIOLET, (86, 44, 116), VIOLET, LILAC,
                               PINK_LILAC, PALE_LILAC], lo=20, hi=240)


TRIDENT_N = 32
DROPLET = (222, 190, 250, 255)


def build_trident_icon() -> Image.Image:
    """Vanilla proportions: 32x32 upright trident, strong purple head,
    silver shaft, subtle silver accents. Head is not wider than vanilla."""
    a = np.zeros((TRIDENT_N, TRIDENT_N, 4), np.uint8)

    def rect(x0, x1, y0, y1, c):
        a[y0:y1 + 1, x0:x1 + 1, 0:3] = c[:3]
        a[y0:y1 + 1, x0:x1 + 1, 3] = 255

    # shaft: silver with a darker right edge and a light highlight column
    rect(15, 16, 12, 30, SILVER)
    rect(16, 16, 12, 30, SILVER_DARK)
    rect(15, 15, 13, 29, SILVER_LIGHT)
    rect(14, 17, 29, 30, SILVER_DARK)
    rect(14, 17, 31, 31, SILVER_DEEP)
    # neck
    rect(14, 17, 10, 12, VIOLET)
    rect(14, 14, 10, 12, DEEP_VIOLET)
    rect(17, 17, 10, 12, DEEP_VIOLET)
    rect(14, 17, 10, 10, SILVER_LIGHT)          # silver collar accent
    # cross bar
    rect(11, 20, 9, 10, VIOLET)
    rect(11, 20, 9, 9, LILAC)
    rect(11, 11, 9, 10, DEEP_VIOLET)
    rect(20, 20, 9, 10, DEEP_VIOLET)
    # three prongs
    for (x0, x1) in ((11, 12), (15, 16), (19, 20)):
        rect(x0, x1, 3, 8, VIOLET)
        rect(x0, x0, 4, 8, LILAC)
        rect(x1, x1, 4, 8, DEEP_VIOLET)
        rect(x0, x1, 2, 2, PALE_LILAC)          # bright tip
        rect(x0, x0, 3, 3, PALE_LILAC)
        rect(x0, x1, 8, 8, PINK_LILAC)          # accent at the base
    return Image.fromarray(a, "RGBA")


def build_trident_animation(base: Image.Image) -> Image.Image:
    """4 frames: a violet water droplet runs down each prong tip."""
    frames = [base]
    tips = [(11, 4), (15, 4), (19, 4)]
    for i in range(1, 4):
        f = np.array(base).copy()
        for k, (x, y) in enumerate(tips):
            dy = (i + k) % 4
            yy = y + 1 + dy
            f[yy, x] = DROPLET
            if dy >= 2:                          # small spray pixel beside it
                f[yy, x + 1] = (*PALE_LILAC, 200)
        frames.append(Image.fromarray(f, "RGBA"))
    sheet = Image.new("RGBA", (base.width * len(frames), base.height), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        sheet.paste(f, (i * base.width, 0))
    return sheet


def build_mace_icon() -> Image.Image:
    """Vanilla mace shape/size, clean lilac overlay instead of steel/blue."""
    img = load_van("v_item_mace.png")
    a = np.array(img).astype(np.float32)
    lum = _luma(a)
    vis = a[..., 3] > 8
    lo, hi = float(lum[vis].min()), float(lum[vis].max())
    t = np.clip((lum - lo) / max(1e-6, hi - lo), 0, 1) ** 0.70
    ramp = [DEEP_VIOLET, (86, 44, 116), VIOLET, LILAC, PINK_LILAC,
            PALE_LILAC, (246, 236, 252)]
    idx = np.round(t * (len(ramp) - 1)).astype(int)
    lut = np.array([[r, g, b, 255] for (r, g, b) in ramp], np.uint8)
    out = lut[idx.reshape(-1)].reshape(a.shape).astype(np.uint8)
    out[..., 3] = a[..., 3].astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def build_glint() -> None:
    import purple_items as pi
    mid = pi.glint(128).convert("RGB")
    arr = np.array(mid).astype(np.float32)

    def boost(f: float, add: float) -> Image.Image:
        o = np.clip(arr * f + add, 0, 255).astype(np.uint8)
        return Image.fromarray(o, "RGB").quantize(colors=48, method=Image.MEDIANCUT,
                                                  dither=Image.NONE)
    # items get the visible one, armour the strongest (F5 / armour stands)
    save(boost(1.30, 10), TEX / "misc/enchanted_glint_item.png")
    save(boost(1.75, 18), TEX / "misc/enchanted_glint_armor.png")
    # enchanted_glint_entity.png does not exist in 1.21.11 (verified against the
    # vanilla asset index) -- entity armour uses the armour glint above


# --------------------------------------------------------------------------- #
# 2 -- sky
# --------------------------------------------------------------------------- #
def build_clouds() -> Image.Image:
    """Purple cloud layer for the vanilla clouds.png slot (seamless 256x256)."""
    rng = np.random.default_rng(77)
    n = 256
    # periodic value noise: build in frequency space so the tile wraps
    def pnoise(freq: int) -> np.ndarray:
        g = rng.random((freq, freq)).astype(np.float32)
        y = np.linspace(0, freq, n, endpoint=False)
        x = np.linspace(0, freq, n, endpoint=False)
        xi, yi = np.floor(x).astype(int), np.floor(y).astype(int)
        fx, fy = x - xi, y - yi
        fx = fx * fx * (3 - 2 * fx)
        fy = fy * fy * (3 - 2 * fy)
        g00 = g[np.ix_(yi % freq, xi % freq)]
        g10 = g[np.ix_(yi % freq, (xi + 1) % freq)]
        g01 = g[np.ix_((yi + 1) % freq, xi % freq)]
        g11 = g[np.ix_((yi + 1) % freq, (xi + 1) % freq)]
        top = g00 * (1 - fx) + g10 * fx
        bot = g01 * (1 - fx) + g11 * fx
        return top * (1 - fy) + bot * fy
    f = 0.5 * pnoise(4) + 0.3 * pnoise(8) + 0.2 * pnoise(16)
    f = (f - f.min()) / max(1e-6, f.max() - f.min())
    alpha = np.clip((f - 0.42) / 0.40, 0, 1) ** 0.85
    tint = np.clip(f, 0, 1)
    img = np.zeros((n, n, 4), np.uint8)
    img[..., 0] = (226 + tint * 26).astype(np.uint8)
    img[..., 1] = (198 + tint * 30).astype(np.uint8)
    img[..., 2] = (238 + tint * 17).astype(np.uint8)
    img[..., 3] = (alpha * 235).astype(np.uint8)
    return Image.fromarray(img, "RGBA")


def build_sky_items() -> None:
    """Remove the broken 3x2 atlas, ship only vanilla-safe sky assets."""
    for d in ("optifine", "mcpatcher"):
        p = STAGE / f"assets/minecraft/{d}"
        if p.exists():
            shutil.rmtree(p)
            print(f"    removed {d}/ (3x2 cubemap atlas, broke the skydome)")
    save(build_clouds(), TEX / "environment/clouds.png")
    print("    vanilla-safe: environment/clouds.png (purple cloud layer only)")


# --------------------------------------------------------------------------- #
# 3 -- models
# --------------------------------------------------------------------------- #
TRIDENT_IN_HAND = {
    "textures": {"particle": "minecraft:item/trident"},
    "display": {
        "thirdperson_righthand": {"rotation": [0, 60, 0],
                                  "translation": [0, 4, 0.5],
                                  "scale": [0.72, 0.72, 0.72]},
        "thirdperson_lefthand": {"rotation": [0, 60, 0],
                                 "translation": [0, 4, 0.5],
                                 "scale": [0.72, 0.72, 0.72]},
        "firstperson_righthand": {"rotation": [0, -90, 25],
                                  "translation": [1.13, 3.2, 1.13],
                                  "scale": [0.68, 0.68, 0.68]},
        "firstperson_lefthand": {"rotation": [0, 90, -25],
                                 "translation": [1.13, 3.2, 1.13],
                                 "scale": [0.68, 0.68, 0.68]},
        "gui": {"rotation": [15, 0, 0], "translation": [0, 0, 0],
                "scale": [1.0, 1.0, 1.0]},
    },
}


def build_models() -> None:
    # ---- mace: the 3D override is deleted, vanilla shape comes back --------
    drop("assets/minecraft/items/mace.json")
    drop("assets/minecraft/models/item/mace.json")
    drop("assets/minecraft/textures/item/mace_3d.png")

    # ---- trident: no model/item override, vanilla 3D renderer -------------
    drop("assets/minecraft/items/trident.json")
    drop("assets/minecraft/items/trident_throwing.json")
    drop("assets/minecraft/models/item/trident.json")
    drop("assets/minecraft/textures/item/trident_3d.png")
    # only the display transform of the vanilla in-hand model is touched, so
    # the trident is a bit smaller in the hand and untouched in the hotbar
    write_json("assets/minecraft/models/item/trident_in_hand.json", TRIDENT_IN_HAND)

    # ---- golden apple: vanilla texture and vanilla display ----------------
    drop("assets/minecraft/models/item/golden_apple.json")
    save(load_van("golden_apple.png").convert("RGBA"),
         TEX / "item/golden_apple.png")
    # enchanted golden apple stays the custom OP design (flip with one line):
    # vanilla apple texture instead of item/enchanted_golden_apple.png
    print("    golden_apple -> vanilla | enchanted_golden_apple stays custom "
          "(models/item/enchanted_golden_apple.json)")


# --------------------------------------------------------------------------- #
# 4 -- branding
# --------------------------------------------------------------------------- #
def build_pack_meta() -> None:
    """Readable title: line 1 pack name, line 2 author."""
    meta = {
        "pack": {
            "min_format": [75, 0],
            "max_format": [75, 0],
            "description": "J7YX 200 Follower Special\nMade by Parsival",
        }
    }
    (STAGE / "pack.mcmeta").write_text(json.dumps(meta, indent=2) + "\n")


def build_cover() -> None:
    """Supplied cover, 1:1 (only scaled to 512x512, no recolour, no new motif)."""
    im = Image.open(UP / "image-27.png").convert("RGB")
    save(im.resize((512, 512), Image.LANCZOS), STAGE / "pack.png")


def _seam_row(img: Image.Image) -> int:
    a = np.array(img.convert("RGB")).astype(np.float32)
    rows = np.abs(np.diff(a, axis=0)).mean(axis=(1, 2))
    return int(np.argmax(rows)) + 1


def build_title() -> None:
    # --- background: supplied cloud render, its hard lower band removed by
    # mirroring the sky above it and hiding the mirror line in a soft haze band
    sky = Image.open(REPO / "art/title_clouds.png").convert("RGB")
    cut = _seam_row(sky)
    top = sky.crop((0, 0, sky.width, cut))
    bottom = top.crop((0, 0, top.width, sky.height - cut)).transpose(Image.FLIP_TOP_BOTTOM)
    canvas = Image.new("RGB", (sky.width, sky.height))
    canvas.paste(top, (0, 0))
    canvas.paste(bottom, (0, cut))
    blur = canvas.filter(ImageFilter.GaussianBlur(14))
    band = 95
    ys = np.arange(sky.height)
    w = np.clip(1 - np.abs(ys - cut) / band, 0, 1) ** 1.4
    mask = Image.fromarray((w[:, None] * np.ones((1, sky.width)) * 255).astype(np.uint8), "L")
    canvas = Image.composite(blur, canvas, mask)
    bg = canvas.resize((1344, 756), Image.LANCZOS)
    bg = bg.quantize(colors=192, method=Image.MEDIANCUT, dither=Image.FLOYDSTEINBERG)
    save(bg, TEX / "gui/title/background/panorama_overlay.png")

    # --- title wordmark: J7YX logo inside the vanilla 1024x256 slot --------
    logo = Image.open(UP / "image-28.png").convert("RGBA")
    a = np.array(logo)
    ys2, xs = np.where(a[..., 3] > 10)
    logo = logo.crop((int(xs.min()), int(ys2.min()), int(xs.max()) + 1, int(ys2.max()) + 1))
    slot = Image.new("RGBA", (1024, 256), (0, 0, 0, 0))
    w2 = 620
    h2 = max(1, round(logo.height * w2 / logo.width))
    logo = logo.resize((w2, h2), Image.LANCZOS)
    slot.alpha_composite(logo, ((1024 - w2) // 2, (256 - h2) // 2))
    save(slot, TEX / "gui/title/minecraft.png")


# --------------------------------------------------------------------------- #
# 5 -- particles, sound, assembly
# --------------------------------------------------------------------------- #
# only textures that belong to exactly one particle type -- shared block/item
# textures (generic_*, flash, flame, lava, ...) are never touched
PARTICLES = ([(f"critical_hit", 8)]
             + [(f"sweep_{i}", 32) for i in range(8)]
             + [(f"explosion_{i}", 32) for i in range(16)]
             + [(f"gust_{i}", 32) for i in range(12)]
             + [(f"small_gust_{i}", 8) for i in range(7)]
             + [(f"big_smoke_{i}", 16) for i in range(12)])


def build_particles() -> None:
    for name, size in PARTICLES:
        save(Image.new("RGBA", (size, size), (0, 0, 0, 0)),
             TEX / f"particle/{name}.png")
    print(f"    {len(PARTICLES)} particle textures made fully transparent")


def build_shield_sound() -> None:
    """Short clean metallic shield break, self-made, shipped as OGG Vorbis."""
    sr = 44100
    dur = 0.42
    t = np.arange(int(sr * dur)) / sr
    rng = np.random.default_rng(7)
    # inharmonic metal partials
    sig = np.zeros_like(t)
    for freq, amp, decay, phase in ((282, 0.55, 16, 0.0), (659, 0.40, 20, 0.7),
                                    (1183, 0.30, 24, 1.3), (1867, 0.22, 28, 2.1),
                                    (2711, 0.14, 34, 0.4)):
        sig += amp * np.sin(2 * np.pi * freq * t + phase) * np.exp(-decay * t)
    # crack transient + short noise tail (the shattering wood/metal part)
    noise = rng.normal(0, 1, t.size)
    sig += 0.45 * noise * np.exp(-38 * t)
    att = min(1.0, 0.0025)
    sig[: int(sr * att)] *= np.linspace(0, 1, int(sr * att))
    sig *= np.minimum(1.0, t / 0.004)
    sig /= max(1e-9, np.max(np.abs(sig))) / 0.92
    import soundfile as sf
    p = STAGE / "assets/minecraft/sounds/item/shield/break_j7yx.ogg"
    p.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(p), sig.astype(np.float32), sr, format="OGG", subtype="VORBIS")
    print(f"    sound item/shield/break_j7yx.ogg ({p.stat().st_size/1024:.1f} KiB)")


def build_sounds_json() -> None:
    """Merge: keep every existing event, point the shield break at the new OGG."""
    path = STAGE / "assets/minecraft/sounds.json"
    data = json.loads(path.read_text()) if path.exists() else {}
    data["item.shield.break"] = {
        "subtitle": "subtitles.item.shield.break",
        "sounds": [{"name": "item/shield/break_j7yx", "volume": 1.0, "pitch": 1.0}],
    }
    path.write_text(json.dumps(dict(sorted(data.items())), indent=2) + "\n")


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


def _zip_bytes(name: str) -> bytes:
    with zipfile.ZipFile(BASE) as z:
        return z.read(name)


def main() -> None:
    if STAGE.exists():
        shutil.rmtree(STAGE)
    STAGE.mkdir(parents=True)
    with zipfile.ZipFile(BASE) as z:
        z.extractall(STAGE)
    print(f"base: {BASE.name}")

    # ---- c1 textures -----------------------------------------------------
    st = build_stone()
    save(st, TEX / "block/stone.png")
    save(ups(st, 12), TMP / "pv_stone.png")

    ely = build_elytra_item(Image.open(io.BytesIO(_zip_bytes(
        "assets/minecraft/textures/item/elytra.png"))))
    save(ely, TEX / "item/elytra.png")
    ely_b = build_elytra_item(Image.open(io.BytesIO(_zip_bytes(
        "assets/minecraft/textures/item/elytra_broken.png"))))
    save(ely_b, TEX / "item/elytra_broken.png")
    save(build_elytra_wings(), TEX / "entity/equipment/wings/elytra.png")
    save(ups(ely, 12), TMP / "pv_elytra.png")

    tri = build_trident_icon()
    save(ups(tri, 8), TMP / "pv_trident.png")
    sheet = build_trident_animation(tri)
    save(sheet, TEX / "item/trident.png")
    (TEX / "item/trident.png.mcmeta").write_text(json.dumps(
        {"animation": {"frametime": 3, "interpolate": True,
                       "frames": [0, 1, 2, 3, 2, 1]}}, indent=2) + "\n")
    save(ups(sheet.crop((0, 0, 32, 32)), 8), TMP / "pv_trident_f0.png")

    mace = build_mace_icon()
    save(mace, TEX / "item/mace.png")
    save(ups(mace, 12), TMP / "pv_mace.png")

    build_glint()
    checkpoint("c1_textures")

    # ---- c2 sky ----------------------------------------------------------
    build_sky_items()
    checkpoint("c2_sky")

    # ---- c3 models -------------------------------------------------------
    build_models()
    checkpoint("c3_models")

    # ---- c4 branding -----------------------------------------------------
    build_pack_meta()
    build_cover()
    build_title()
    checkpoint("c4_branding")

    # ---- c5 final --------------------------------------------------------
    build_particles()
    build_shield_sound()
    build_sounds_json()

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
