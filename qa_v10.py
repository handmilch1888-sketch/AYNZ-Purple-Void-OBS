#!/usr/bin/env python3
"""QA + preview renders for J7YX 200 Special."""
from __future__ import annotations

import io
import json
import hashlib
import math
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import purple_core as pc

TEX = pc.STAGE / pc.TEX
OUT = Path("/tmp/p10")
OUT.mkdir(exist_ok=True)


def blue_pixels() -> list[tuple[str, int, float]]:
    """Report textures that still contain saturated blue/cyan pixels."""
    hits = []
    for p in sorted((pc.STAGE / "assets").rglob("*.png")):
        im = Image.open(p).convert("RGBA")
        a = np.array(im).astype(np.float32) / 255.0
        h, s, v = pc._rgb_to_hsv(a[..., :3])
        # true cyan/blue band; violet (>=248 deg) is the pack colour, not a leftover
        mask = (h >= 165) & (h <= 247) & (s > 0.20) & (v > 0.12) & (a[..., 3] > 0.2)
        n = int(mask.sum())
        if n:
            hits.append((p.relative_to(pc.STAGE).as_posix(), n, float(mask.mean())))
    return hits


def sheet(paths, cell=56, cols=8, scale=2, bg=(26, 22, 36, 255)):
    rows = (len(paths) + cols - 1) // cols
    cv = Image.new("RGBA", (cols * (cell + 4), rows * (cell + 4)), bg)
    for i, p in enumerate(paths):
        im = pc.load(p)
        im.thumbnail((cell, cell), Image.NEAREST)
        cv.alpha_composite(im, (i % cols * (cell + 4) + (cell - im.width) // 2,
                                i // cols * (cell + 4) + (cell - im.height) // 2))
    return cv.resize((cv.width * scale, cv.height * scale), Image.NEAREST)


# --------------------------------------------------------------------------- #
# Cheap isometric preview of an item model (flat-shaded boxes)
# --------------------------------------------------------------------------- #
def render_model(model: dict, tex_path: Path, size=(320, 320), yaw=35, pitch=22):
    tex = Image.open(tex_path).convert("RGB")
    tw, th = tex.size
    ta = np.array(tex).astype(np.float32)

    def sample(uv):
        u0, v0, u1, v1 = uv
        x0, y0 = int(u0 / 32 * tw) % tw, int(v0 / 32 * th) % th
        x1, y1 = max(x0 + 1, int(u1 / 32 * tw)), max(y0 + 1, int(v1 / 32 * th))
        patch = ta[y0:y1, x0:x1].reshape(-1, 3)
        return patch.mean(0)

    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    R_y = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    R_x = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])
    xs = [e["from"][0] for e in model["elements"]] + [e["to"][0] for e in model["elements"]]
    ys = [e["from"][1] for e in model["elements"]] + [e["to"][1] for e in model["elements"]]
    ext = max(max(xs) - min(xs), max(ys) - min(ys), 1)
    scale = size[0] / (ext * 2.1)
    midx, midy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2

    def proj(v):
        p = R_x @ (R_y @ np.array(v, np.float32))
        return (size[0] / 2 + (p[0] - midx) * scale,
                size[1] / 2 - (p[1] - midy) * scale, p[2])

    img = Image.new("RGB", size, (22, 18, 32))
    d = ImageDraw.Draw(img)
    faces = []
    for el in model["elements"]:
        x0, y0, z0 = el["from"]
        x1, y1, z1 = el["to"]
        pts = [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1),
               (x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)]
        quad = {"north": (0, 1, 5, 4), "south": (3, 2, 6, 7),
                "west": (0, 3, 7, 4), "east": (1, 2, 6, 5),
                "up": (4, 5, 6, 7), "down": (0, 3, 2, 1)}
        shade = {"up": 1.0, "down": 0.5, "north": 0.85, "south": 0.7,
                 "east": 0.78, "west": 0.62}
        for f, idx in quad.items():
            poly = [proj(pts[i]) for i in idx]
            z = sum(p[2] for p in poly) / 4
            faces.append((z, [(p[0], p[1]) for p in poly],
                          np.clip(sample(el["faces"][f]["uv"]) * shade[f], 0, 255)))
    for z, poly, col in sorted(faces, key=lambda t: t[0]):
        d.polygon(poly, fill=tuple(int(c) for c in col))
    return img


def main() -> None:
    # previews
    blocks = sorted((TEX / "block").glob("*.png"))
    sheet(blocks).save(OUT / "blocks.png")
    items = sorted((TEX / "item").glob("*.png"))
    sheet(items).save(OUT / "items.png")
    sheet(sorted((TEX / "particle").glob("*.png")), cell=40).save(OUT / "particles.png")
    launcher = Image.new("RGB", (512, 512), (0, 0, 0))
    launcher.paste(Image.open(pc.STAGE / "pack.png").convert("RGB"), (0, 0))
    launcher.save(OUT / "pack.png")
    inv = pc.load(TEX / "gui/container/inventory.png")
    inv.resize((768, 768), Image.NEAREST).save(OUT / "inventory.png")
    home = Image.open(TEX / "gui/title/background/panorama_overlay.png").convert("RGB")
    home.resize((896, 504), Image.LANCZOS).save(OUT / "home.png")
    sky = pc.load(pc.STAGE / "assets/minecraft/optifine/sky/world0/sky1.png")
    sky.resize((900, int(900 * sky.height / sky.width)), Image.LANCZOS).save(OUT / "sky.png")

    models = (pc.STAGE / "assets/minecraft/models/item")
    mace_model = json.loads((models / "mace.json").read_text())
    trident_model = json.loads((models / "trident.json").read_text())
    views = []
    for yaw in (0, 40, 90):
        views.append(render_model(mace_model, TEX / "item/mace_3d.png", (200, 260), yaw=yaw))
        views.append(render_model(trident_model, TEX / "item/trident_3d.png", (200, 260), yaw=yaw))
    cv = Image.new("RGB", (200 * len(views), 260), (22, 18, 32))
    for i, v in enumerate(views):
        cv.paste(v, (i * 200, 0))
    cv.save(OUT / "models.png")

    # ---- report ----
    z = zipfile.ZipFile(pc.OUT_ZIP)
    bad_zip = z.testzip()
    names = z.namelist()
    bad_png, dims = [], {}
    for n in names:
        if n.endswith(".png"):
            try:
                im = Image.open(io.BytesIO(z.read(n)))
                im.load()
                dims[n] = im.size
            except Exception as e:                       # pragma: no cover
                bad_png.append((n, str(e)))
    bad_json = []
    for n in names:
        if n.endswith((".json", ".mcmeta")):
            try:
                json.loads(z.read(n))
            except Exception as e:                       # pragma: no cover
                bad_json.append((n, str(e)))
    meta = json.loads(z.read("pack.mcmeta"))
    missing = []
    for n in names:
        if n.startswith("assets/minecraft/models/") and n.endswith(".json"):
            m = json.loads(z.read(n))
            for ref in m.get("textures", {}).values():
                p = "assets/minecraft/textures/" + ref.split(":")[-1] + ".png"
                if p not in names:
                    missing.append((n, p))

    data = open(pc.OUT_ZIP, "rb").read()
    report = {
        "zip_bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "entries": len(names),
        "zip_testzip": bad_zip,
        "png_decode_failures": bad_png,
        "json_failures": bad_json,
        "missing_texture_refs": missing,
        "pack_mcmeta": meta,
        "not_16x16": {k: v for k, v in dims.items() if v != (16, 16)},
        "blue_pixels": blue_pixels()[:20],
        "blue_file_count": len(blue_pixels()),
    }
    (OUT / "report.json").write_text(json.dumps(report, indent=2))
    print(json.dumps({k: report[k] for k in
                      ("zip_bytes", "sha256", "entries", "zip_testzip",
                       "png_decode_failures", "json_failures", "missing_texture_refs",
                       "blue_file_count")}, indent=2))
    print("blue left in:", report["blue_pixels"][:8])


if __name__ == "__main__":
    main()
