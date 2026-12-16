#!/usr/bin/env python3
"""J7YX 200 Special -- v11 delta build.

Works on the *existing* v10 build ZIP (checkpoint /tmp/base/v10_base.zip) and
applies the change request: totem, apples, obsidian, cobweb, grass, stone,
sky, trident, glint, recipe-book button, shield sound, new cover/logo/home.
"""
from __future__ import annotations

import json
import math
import shutil
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import purple_core as pc

REPO = Path(__file__).resolve().parent
BASE = Path("/tmp/base/v10_base.zip")
UP = Path("/tmp/arena-coding-uploads")
STAGE = REPO / "J7YX_200_Special"
OUT = REPO / "J7YX_200_Special_1.21.11.zip"
TEX = STAGE / pc.TEX
TMP = Path("/tmp/cp11")
TMP.mkdir(exist_ok=True)

WHITE = (255, 255, 255, 255)
PINK_LILAC = (199, 124, 226, 255)      # mid pink-lilac
DARK_LILAC = (116, 58, 158, 255)       # relatively dark lila
LEAF_GREEN = (86, 138, 70, 255)
LEAF_LIGHT = (150, 196, 128, 255)
LEAF_PINK = (196, 126, 158, 255)


def save(img: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path)


def checkpoint(name: str) -> None:
    """Write an intermediate ZIP so every step has a comparison state."""
    p = TMP / f"{name}.zip"
    files = sorted(f for f in STAGE.rglob("*") if f.is_file())
    with zipfile.ZipFile(p, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for f in files:
            z.write(f, f.relative_to(STAGE).as_posix())
    print(f"  checkpoint {p.name}: {len(files)} files, {p.stat().st_size/1024:.0f} KiB")


# --------------------------------------------------------------------------- #
# 1 -- Totem: vanilla gold + four lila eyes
# --------------------------------------------------------------------------- #
def build_totem() -> Image.Image:
    """Gold body (the pre-purple totem) with the new four-pixel eye design."""
    base = Image.open(io_bytes(pc.BASE_ZIP, "assets/minecraft/textures/item/totem_of_undying.png"))
    a = np.array(base.convert("RGBA"))
    eyes = {
        # left eye (outer = x5, inner = x6)
        (5, 5): WHITE, (6, 5): PINK_LILAC, (5, 6): PINK_LILAC, (6, 6): DARK_LILAC,
        # right eye, mirrored
        (9, 5): WHITE, (10, 5): PINK_LILAC, (9, 6): PINK_LILAC, (10, 6): DARK_LILAC,
    }
    for (x, y), c in eyes.items():
        a[y, x] = c
    return Image.fromarray(a, "RGBA")


def io_bytes(zip_path: Path, name: str) -> __import__("io").BytesIO:
    import io
    with zipfile.ZipFile(zip_path) as z:
        return io.BytesIO(z.read(name))


# --------------------------------------------------------------------------- #
# 2 -- Apples: unconventional gold + green leaf with a pink-green accent
# --------------------------------------------------------------------------- #
GOLD_MAP = {
    # old gold -> warmer amber / rose gold (still readable as "gold")
    (242, 196, 18): (246, 172, 56),
    (249, 227, 103): (252, 208, 116),
    (246, 212, 58): (250, 188, 74),
    (231, 167, 5): (232, 150, 40),
    (223, 153, 3): (224, 138, 34),
    (209, 139, 11): (206, 124, 30),
    (194, 117, 8): (188, 106, 24),
    (174, 100, 8): (168, 90, 20),
    (146, 84, 14): (140, 74, 18),
    (109, 56, 8): (104, 52, 14),
    (254, 245, 173): (255, 240, 214),
}

LEAF = [(19, 6), (20, 6), (21, 6),
        (19, 7), (20, 7), (21, 7),
        (20, 8), (21, 8)]


def _add_leaf(a: np.ndarray) -> np.ndarray:
    for i, (x, y) in enumerate(LEAF):
        a[y, x] = LEAF_GREEN
    # pink-green accent on the two outer leaf pixels
    a[6, 21] = LEAF_LIGHT
    a[7, 21] = LEAF_PINK
    a[6, 19] = (66, 112, 54, 255)
    return a


def build_apples() -> tuple[Image.Image, Image.Image]:
    gold = np.array(Image.open(io_bytes(pc.BASE_ZIP, "assets/minecraft/textures/item/golden_apple.png")).convert("RGBA"))
    ench = np.array(Image.open(io_bytes(pc.BASE_ZIP, "assets/minecraft/textures/item/enchanted_golden_apple.png")).convert("RGBA"))

    def recode(a):
        out = a.copy()
        for y in range(a.shape[0]):
            for x in range(a.shape[1]):
                px = tuple(int(v) for v in a[y, x, :3])
                if a[y, x, 3] > 0 and px in GOLD_MAP:
                    out[y, x, :3] = GOLD_MAP[px]
        return out

    gold = _add_leaf(recode(gold))
    ench = _add_leaf(recode(ench))
    # the OP gap keeps its purple rim + purple stem, gets a brighter leaf edge
    ench[6, 20] = LEAF_LIGHT
    return Image.fromarray(gold, "RGBA"), Image.fromarray(ench, "RGBA")


# --------------------------------------------------------------------------- #
# 3 -- Obsidian without the stripe, stone as a very light clean grey
# --------------------------------------------------------------------------- #
def build_obsidian() -> Image.Image:
    import purple_blocks as pb
    base = pb.periodic_noise(16, [(1, 2), (2, 1), (2, 2)], 31)
    detail = pb.periodic_noise(16, [(3, 3), (4, 2)], 32)
    vals = 0.8 * base + 0.2 * detail
    return Image.fromarray(pb.ramp_image(vals, pb.OBSIDIAN_RAMP, levels=4), "RGBA")


STONE_LIGHT = [(150, 148, 158), (158, 156, 166), (166, 164, 172),
               (174, 172, 180), (182, 180, 188)]


def build_stone() -> Image.Image:
    import purple_blocks as pb
    base = pb.periodic_noise(16, [(1, 1), (2, 1), (1, 2)], 77)
    detail = pb.periodic_noise(16, [(3, 2), (2, 3)], 78)
    vals = 0.75 * base + 0.25 * detail
    vals = np.clip(0.15 + 0.8 * vals, 0, 1)
    return Image.fromarray(pb.ramp_image(vals, STONE_LIGHT, levels=5), "RGBA")


def build_grass_top() -> Image.Image:
    """Cleaner grass: three calm greens, almost no pixel noise."""
    rng = np.random.default_rng(5)
    base = (92, 148, 66)
    dark = (78, 130, 56)
    light = (108, 166, 78)
    a = np.zeros((16, 16, 4), np.uint8)
    for y in range(16):
        for x in range(16):
            r = rng.random()
            c = base if r < 0.62 else (dark if r < 0.86 else light)
            a[y, x] = (*c, 255)
    # very soft large-scale variation so it does not look like flat plastic
    for y in range(16):
        for x in range(16):
            if (x + y) % 7 == 0 and rng.random() < 0.35:
                a[y, x] = (*dark, 255)
    return Image.fromarray(a, "RGBA")


def build_cobweb() -> Image.Image:
    """A clean square web: frame + diagonals, white on transparent."""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    w = (255, 255, 255, 255)
    d.rectangle([0, 0, 15, 15], outline=w)
    d.line([(0, 0), (15, 15)], fill=w)
    d.line([(15, 0), (0, 15)], fill=w)
    d.line([(7, 0), (7, 15)], fill=w)
    d.line([(0, 7), (15, 7)], fill=w)
    # inner square, one pixel in from the frame
    d.rectangle([4, 4, 11, 11], outline=w)
    return img


# --------------------------------------------------------------------------- #
# 4 -- Seamless purple void sky (3D field -> every cube edge matches)
# --------------------------------------------------------------------------- #
GRID = 64
rng = np.random.default_rng(2024)
_NOISE = rng.random((GRID, GRID, GRID)).astype(np.float32)


def _sample3(p: np.ndarray) -> np.ndarray:
    i0 = np.floor(p).astype(int)
    f = p - i0
    f = f * f * (3 - 2 * f)
    out = np.zeros(len(p), np.float32)
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = ((f[:, 0] if dx else 1 - f[:, 0]) *
                     (f[:, 1] if dy else 1 - f[:, 1]) *
                     (f[:, 2] if dz else 1 - f[:, 2]))
                out += w * _NOISE[(i0[:, 0] + dx) % GRID,
                                  (i0[:, 1] + dy) % GRID,
                                  (i0[:, 2] + dz) % GRID]
    return out


def build_sky(face: int = 384) -> tuple[Image.Image, dict]:
    """Six cube faces of one continuous 3D nebula -> no seams by construction.

    All six faces are sampled in a single pass and normalised together, so no
    face can end up brighter than its neighbour (the square edges of the first
    attempt came from per-face normalisation).
    """
    # same face order as the previous build (3 x 2 grid): bottom, top, east,
    # south, west, north
    faces = {
        "bottom": ((0, -1, 0), (0, 0, 1)),
        "top": ((0, 1, 0), (0, 0, -1)),
        "east": ((1, 0, 0), (0, 1, 0)),
        "south": ((0, 0, 1), (0, 1, 0)),
        "west": ((-1, 0, 0), (0, 1, 0)),
        "north": ((0, 0, -1), (0, 1, 0)),
    }
    order = ["bottom", "top", "east", "south", "west", "north"]
    t = np.linspace(-1, 1, face, dtype=np.float32)
    X, Y = np.meshgrid(t, t[::-1])

    dirs, blocks = [], []
    for name in order:
        front, up = (np.array(v, np.float32) for v in faces[name])
        right = np.cross(up, front)
        d = (right[None, None, :] * X[..., None] +
             up[None, None, :] * Y[..., None] + front[None, None, :])
        d /= np.linalg.norm(d, axis=-1, keepdims=True)
        blocks.append(d)
        dirs.append(d.reshape(-1, 3))
    all_d = np.concatenate(dirs, 0)

    n = fbm(all_d, octaves=4, base_freq=2.1, gain=0.50, lac=2.0)
    n = (n - n.min()) / max(1e-6, n.max() - n.min())
    # ridged noise turns the smooth blobs into thin nebula filaments
    ridge = (1.0 - np.abs(2.0 * n - 1.0)) ** 2.2
    dens = np.clip(0.38 * ridge + 0.62 * n, 0, 1)
    dens = dens ** 1.25

    lo = np.array(pc.VOID0, np.float32) / 255
    deep = np.array([28, 17, 46], np.float32) / 255
    mid = np.array([74, 40, 122], np.float32) / 255
    hi = np.array(pc.PURPLE, np.float32) / 255
    top = np.array(pc.LAVENDER, np.float32) / 255

    r = dens[..., None]
    rgb = lo * (1 - r) + deep * r
    band = np.clip((dens - 0.42) / 0.34, 0, 1)[..., None]
    rgb = rgb * (1 - band) + mid * band
    band2 = np.clip((dens - 0.62) / 0.22, 0, 1)[..., None]
    rgb = rgb * (1 - band2) + hi * band2
    core = np.clip((dens - 0.82) / 0.18, 0, 1)[..., None] ** 1.4
    rgb = rgb * (1 - core * 0.8) + top * core * 0.8

    rgb = np.clip(rgb * 255, 0, 255)
    canvas = Image.new("RGB", (face * 3, face * 2))
    for idx, name in enumerate(order):
        arr = rgb[idx * face * face:(idx + 1) * face * face].reshape(face, face, 3)
        # stars, one seed per face, slightly violet-white
        srng = np.random.default_rng(1000 + idx)
        stars = srng.random((face, face))
        mask = stars > 0.99930
        mask[:2, :] = mask[-2:, :] = False      # keep the cube edges pixel-exact
        mask[:, :2] = mask[:, -2:] = False
        arr[mask] = np.array([0.93, 0.90, 1.0], np.float32) * 255
        canvas.paste(Image.fromarray(arr.astype(np.uint8), "RGB"),
                     ((idx % 3) * face, (idx // 3) * face))
    edge = {name: rgb[i * face * face:(i + 1) * face * face]
            .reshape(face, face, 3)[[0, -1], :, :].astype(int)
            for i, name in enumerate(order)}
    return canvas, edge


def fbm(p: np.ndarray, octaves: int = 6, base_freq: float = 7.0,
        gain: float = 0.52, lac: float = 2.1) -> np.ndarray:
    total = np.zeros(len(p), np.float32)
    amp, freq, norm = 1.0, base_freq, 0.0
    for _ in range(octaves):
        total += amp * _sample3(p * freq)
        norm += amp
        amp *= gain
        freq *= lac
    return total / norm


def sky_seam_report(face: int = 384) -> dict:
    """Compare every pair of edges that points in the same 3D direction.

    Two cube faces that share an edge sample the same directions along it, so
    a seamless sky must have (nearly) identical colours there.  This is a real
    geometric check, not a visual guess.
    """
    faces = {
        "bottom": ((0, -1, 0), (0, 0, 1)),
        "top": ((0, 1, 0), (0, 0, -1)),
        "east": ((1, 0, 0), (0, 1, 0)),
        "south": ((0, 0, 1), (0, 1, 0)),
        "west": ((-1, 0, 0), (0, 1, 0)),
        "north": ((0, 0, -1), (0, 1, 0)),
    }
    t = np.linspace(-1, 1, face, dtype=np.float32)
    dirs, edge_cols = {}, {}
    img = np.array(Image.open(STAGE / "assets/minecraft/optifine/sky/world0/sky1.png")
                   .convert("RGB")).astype(int)
    for idx, (name, (front, up)) in enumerate(faces.items()):
        front, up = np.array(front, np.float32), np.array(up, np.float32)
        right = np.cross(up, front)
        X, Y = np.meshgrid(t, t[::-1])
        d = (right[None, None, :] * X[..., None] + up[None, None, :] * Y[..., None] + front)
        d /= np.linalg.norm(d, axis=-1, keepdims=True)
        cell = img[(idx // 3) * face:(idx // 3 + 1) * face, (idx % 3) * face:(idx % 3 + 1) * face]
        dirs[name] = d
        edge_cols[name] = {
            "left": (d[:, 0, :].reshape(-1, 3), cell[:, 0, :].reshape(-1, 3)),
            "right": (d[:, -1, :].reshape(-1, 3), cell[:, -1, :].reshape(-1, 3)),
            "top": (d[0, :, :].reshape(-1, 3), cell[0, :, :].reshape(-1, 3)),
            "bottom": (d[-1, :, :].reshape(-1, 3), cell[-1, :, :].reshape(-1, 3)),
        }
    report = {}
    names = list(faces)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            best = None
            for ea, (da, ca) in edge_cols[a].items():
                for eb, (db, cb) in edge_cols[b].items():
                    dot = np.sum(da * db, -1)
                    m = dot > 0.9995
                    if m.mean() < 0.95:
                        continue
                    diff = np.abs(ca[m] - cb[m])
                    val = float(diff.max())
                    if best is None or val < best[0]:
                        best = (val, ea, eb, float(diff.mean()))
            if best:
                report[f"{a}/{b}"] = {"max": round(best[0], 1),
                                      "mean": round(best[3], 1),
                                      "edges": f"{best[1]}-{best[2]}"}
    return report


# --------------------------------------------------------------------------- #
# 5 -- Models: smaller trident and smaller apples in the hand
# --------------------------------------------------------------------------- #
def adjust_models() -> None:
    ti = STAGE / "assets/minecraft/models/item/trident.json"
    m = json.loads(ti.read_text())
    d = m.setdefault("display", {})
    d["firstperson_righthand"] = {"rotation": [0, -90, 25],
                                  "translation": [-1, 8, 1], "scale": [0.62, 0.62, 0.62]}
    d["firstperson_lefthand"] = {"rotation": [0, 90, -25],
                                 "translation": [1, 8, 1], "scale": [0.62, 0.62, 0.62]}
    d["thirdperson_righthand"] = {"rotation": [0, 60, 0],
                                  "translation": [3, 9, -2], "scale": [0.62, 0.62, 0.62]}
    d["thirdperson_lefthand"] = {"rotation": [0, 60, 0],
                                 "translation": [3, 9, 12], "scale": [0.62, 0.62, 0.62]}
    ti.write_text(json.dumps(m, indent=2) + "\n")

    apple_display = {
        "firstperson_righthand": {"rotation": [0, -135, 25], "translation": [0, 2.2, 1.2],
                                  "scale": [0.62, 0.62, 0.62]},
        "firstperson_lefthand": {"rotation": [0, 135, -25], "translation": [0, 2.2, 1.2],
                                 "scale": [0.62, 0.62, 0.62]},
        "thirdperson_righthand": {"rotation": [0, -90, 25], "translation": [0, 3.0, 1.0],
                                  "scale": [0.62, 0.62, 0.62]},
        "thirdperson_lefthand": {"rotation": [0, 90, -25], "translation": [0, 3.0, 1.0],
                                 "scale": [0.62, 0.62, 0.62]},
    }
    for item in ("golden_apple", "enchanted_golden_apple"):
        p = STAGE / f"assets/minecraft/models/item/{item}.json"
        if p.exists():
            m = json.loads(p.read_text())
        else:
            m = {"parent": "minecraft:item/generated",
                 "textures": {"layer0": f"minecraft:item/{item}"}}
        disp = m.setdefault("display", {})
        for k, v in apple_display.items():
            disp[k] = v
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(m, indent=2) + "\n")


# --------------------------------------------------------------------------- #
# 6 -- Glint intensities + recipe book button + shield sound
# --------------------------------------------------------------------------- #
def build_glint() -> None:
    import purple_items as pi
    mid = pi.glint(128).convert("RGB")
    arr = np.array(mid).astype(np.float32)
    strong = np.clip(arr * 1.45 + 12, 0, 255).astype(np.uint8)
    mid_q = mid.quantize(colors=32, method=Image.MEDIANCUT, dither=Image.NONE)
    strong_q = Image.fromarray(strong, "RGB").quantize(colors=40, method=Image.MEDIANCUT,
                                                       dither=Image.NONE)
    save(mid_q, TEX / "misc/enchanted_glint_item.png")
    save(strong_q, TEX / "misc/enchanted_glint_armor.png")


def build_gui_misc() -> None:
    # recipe-book button: fully transparent, correct alpha, no leftovers
    book = STAGE / "assets/minecraft/textures/gui/book.png"
    save(Image.new("RGBA", (16, 16), (0, 0, 0, 0)), book)

    sounds = {
        "item.shield.break": {
            "subtitle": "subtitles.item.shield.break",
            "sounds": [
                {"name": "item/shield/break1", "volume": 1.0, "pitch": 1.15},
                {"name": "item/shield/break2", "volume": 1.0, "pitch": 1.20},
                {"name": "item/shield/break3", "volume": 1.0, "pitch": 1.25},
            ],
        }
    }
    p = STAGE / "assets/minecraft/sounds.json"
    p.write_text(json.dumps(sounds, indent=2) + "\n")


# --------------------------------------------------------------------------- #
# 7 -- New cover, logo, home background
# --------------------------------------------------------------------------- #
def brand_from_upload() -> Image.Image:
    im = Image.open(UP / "image-28.png").convert("RGBA")
    a = np.array(im)
    ys, xs = np.where(a[..., 3] > 10)
    im = im.crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))
    # fit the slot (78 x 25) -- the script needs the height to stay readable
    w = 78
    h = max(1, round(im.height * w / im.width))
    if h > 25:
        h = 25
        w = max(1, round(im.width * h / im.height))
    return im.resize((w, h), Image.LANCZOS)


def build_branding() -> None:
    logo = brand_from_upload()
    inv_path = TEX / "gui/container/inventory.png"
    inv = Image.open(inv_path).convert("RGBA")
    arr = np.array(inv)
    # wipe the old wordmark band by repeating a clean panel row, which keeps the
    # panel's own borders and shading exactly in place
    # the band is vertical-interpolated between the two clean panel rows that
    # sit just above and below it, so the panel gradient stays continuous
    x0, x1, y0, y1 = 92, 175, 56, 81
    top = arr[55].astype(np.float32)
    bot = arr[82].astype(np.float32)
    for y in range(y0, y1 + 1):
        t = (y - y0 + 1) / (y1 - y0 + 2)
        arr[y, x0:x1] = np.clip(top[x0:x1] * (1 - t) + bot[x0:x1] * t, 0, 255).astype(np.uint8)
    inv = Image.fromarray(arr, "RGBA")
    inv.alpha_composite(logo, dest=(94 + (78 - logo.width) // 2, 80 - logo.height))
    save(inv, inv_path)

    # the supplied cover carries a few navy pixels (hue 246 deg) that would read
    # as blue dark areas -- pushed into violet, everything else untouched
    cover = pc.purpleise_image(Image.open(UP / "image-27.png").convert("RGBA"))
    save(cover.convert("RGB").resize((512, 512), Image.LANCZOS), STAGE / "pack.png")

    home = Image.open(UP / "image-30.png").convert("RGB")
    home = home.quantize(colors=192, method=Image.MEDIANCUT, dither=Image.FLOYDSTEINBERG)
    save(home, TEX / "gui/title/background/panorama_overlay.png")


# --------------------------------------------------------------------------- #
# 8 -- assembly
# --------------------------------------------------------------------------- #
def optimise(root: Path) -> int:
    import io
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
    print("base unpacked")

    save(build_totem(), TEX / "item/totem_of_undying.png")
    g, e = build_apples()
    save(g, TEX / "item/golden_apple.png")
    save(e, TEX / "item/enchanted_golden_apple.png")
    save(build_obsidian(), TEX / "block/obsidian.png")
    save(build_stone(), TEX / "block/stone.png")
    save(build_grass_top(), TEX / "block/grass_block_top.png")
    save(build_cobweb(), TEX / "block/cobweb.png")
    build_glint()
    build_gui_misc()
    adjust_models()
    build_branding()
    checkpoint("c1_textures")

    sky, edges = build_sky()
    for d in ("optifine", "mcpatcher"):
        p = STAGE / f"assets/minecraft/{d}/sky/world0/sky1.png"
        save(sky.convert("RGBA"), p)
    save(sky.resize((896, 597), Image.LANCZOS), TMP / "sky_preview.png")
    checkpoint("c2_sky")

    saved = optimise(STAGE)
    if OUT.exists():
        OUT.unlink()
    files = sorted(f for f in STAGE.rglob("*") if f.is_file())
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in files:
            z.write(f, f.relative_to(STAGE).as_posix())
    print(f"optimise {saved/1024:.1f} KiB | files {len(files)} | zip {OUT.stat().st_size/1024/1024:.2f} MiB")


if __name__ == "__main__":
    main()
