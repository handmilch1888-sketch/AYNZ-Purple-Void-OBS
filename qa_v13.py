#!/usr/bin/env python3
"""Static QA for the v13 ZIP: structure, images, json, colour checks."""
import colorsys, hashlib, io, json, zipfile
import numpy as np
from PIL import Image

ZIP = "J7YX_200_Special_v13_1.21.11.zip"
OLD = "J7YX_200_Special_v12_1.21.11.zip"
z, zo = zipfile.ZipFile(ZIP), zipfile.ZipFile(OLD)
names = z.namelist()
raw = open(ZIP, "rb").read()
print(f"zip: {ZIP} | {len(names)} entries | {len(raw)} B | testzip={z.testzip()}")
print("sha256:", hashlib.sha256(raw).hexdigest())

png_bad, json_bad = [], []
blue = []
for n in names:
    if n.endswith(".png"):
        try:
            im = Image.open(io.BytesIO(z.read(n)))
            im.load()
        except Exception as e:
            png_bad.append((n, str(e)))
            continue
        a = np.array(im.convert("RGBA")).astype(np.int16)
        al = a[..., 3]
        mx, mn = a[..., :3].max(-1), a[..., :3].min(-1)
        sat = mx - mn
        m = (al > 40) & (sat > 35) & (a[..., 2] > a[..., 1] + 12) & (a[..., 2] > a[..., 0] + 25) & (a[..., 1] >= a[..., 0] - 5)
        if m.any():
            blue.append((n, int(m.sum()), int((al > 40).sum())))
    elif n.endswith((".json", ".mcmeta")):
        try:
            json.loads(z.read(n))
        except Exception as e:
            json_bad.append((n, str(e)))
print("png invalid:", png_bad)
print("json/mcmeta invalid:", json_bad)
print("blue-ish:", [(n, c, t, round(100 * c / max(1, t), 2)) for n, c, t in blue])
print("pack.mcmeta:", repr(json.loads(z.read("pack.mcmeta"))["pack"]["description"]),
      json.loads(z.read("pack.mcmeta"))["pack"]["min_format"])

def stat(img, mask_hue=None):
    a = np.array(img.convert("RGBA")).astype(np.float32)
    m = a[..., 3] > 40
    if not m.any():
        return None
    rgb = a[..., :3][m] / 255.0
    hsv = np.array([colorsys.rgb_to_hsv(*p) for p in rgb])
    w = hsv[:, 1] + 1e-3
    ang = hsv[:, 0] * 2 * np.pi
    mh = (np.arctan2((np.sin(ang) * w).sum(), (np.cos(ang) * w).sum()) / (2 * np.pi)) % 1.0
    lum = (0.299 * rgb[:, 0] + 0.587 * rgb[:, 1] + 0.114 * rgb[:, 2]).mean() * 255
    return mh * 360, hsv[:, 1].mean(), lum

print("\n-- colour checks (hue deg, sat, lum) --")
for n in ["block/deepslate", "block/cobbled_deepslate", "block/deepslate_bricks",
          "block/stone_bricks", "block/cobblestone", "block/bedrock",
          "block/mossy_cobblestone", "block/glowstone", "block/stone",
          "block/obsidian", "block/grass_block_top"]:
    p = f"assets/minecraft/textures/{n}.png"
    if p not in names:
        print(f"  {n:32s} MISSING")
        continue
    h, s, l = stat(Image.open(io.BytesIO(z.read(p))))
    print(f"  {n:32s} hue {h:5.0f}  sat {s:.2f}  lum {l:5.1f}")

print("\n-- item checks --")
for n in ["item/mace", "item/trident", "item/elytra"]:
    p = f"assets/minecraft/textures/{n}.png"
    im = Image.open(io.BytesIO(z.read(p)))
    h, s, l = stat(im)
    print(f"  {n:16s} {im.size} {im.mode}  hue {h:5.0f} sat {s:.2f} lum {l:5.1f}")
print("  trident.png.mcmeta present:", "assets/minecraft/textures/item/trident.png.mcmeta" in names)
print("  trident_in_hand.json present:", "assets/minecraft/models/item/trident_in_hand.json" in names)

ov = "assets/minecraft/textures/gui/title/background/panorama_overlay.png"
print("\n-- home --")
print("  overlay identical to v12:",
      hashlib.sha256(z.read(ov)).hexdigest() == hashlib.sha256(zo.read(ov)).hexdigest())
print("  gui/title/minecraft.png present:", "assets/minecraft/textures/gui/title/minecraft.png" in names)
print("  gui/book.png alpha sum:",
      int(np.array(Image.open(io.BytesIO(z.read("assets/minecraft/textures/gui/book.png")))).sum()))
with zipfile.ZipFile("J7YX_BlastProtection_CIT_1.21.11.zip") as zc:
    print("\n-- CIT package --", zc.namelist().__len__(), "entries,",
          len([n for n in zc.namelist() if n.endswith(".properties")]), "properties")
