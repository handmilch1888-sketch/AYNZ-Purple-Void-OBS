#!/usr/bin/env python3
"""Static QA for the v15 ZIP."""
import colorsys, hashlib, io, json, zipfile
from pathlib import Path
import numpy as np
from PIL import Image

ZIP, OLD = "J7YX_200_Special_v15_1.21.11.zip", "J7YX_200_Special_v14_1.21.11.zip"
z, zo = zipfile.ZipFile(ZIP), zipfile.ZipFile(OLD)
names = z.namelist(); raw = open(ZIP, "rb").read()
print(f"zip: {ZIP} | {len(names)} entries | {len(raw)} B | testzip={z.testzip()}")
print("sha256:", hashlib.sha256(raw).hexdigest())

bad_png, bad_json, blue = [], [], []
for n in names:
    if n.endswith(".png"):
        try:
            im = Image.open(io.BytesIO(z.read(n))); im.load()
        except Exception as e:
            bad_png.append((n, str(e))); continue
        a = np.array(im.convert("RGBA")).astype(np.int16)
        al = a[..., 3]; mx = a[..., :3].max(-1); mn = a[..., :3].min(-1)
        m = (al > 40) & ((mx - mn) > 35) & (a[..., 2] > a[..., 1] + 12) & (a[..., 2] > a[..., 0] + 25) & (a[..., 1] >= a[..., 0] - 5)
        if m.any():
            blue.append((n, int(m.sum()), int((al > 40).sum())))
    elif n.endswith((".json", ".mcmeta")):
        try:
            json.loads(z.read(n))
        except Exception as e:
            bad_json.append((n, str(e)))
print("png invalid:", bad_png)
print("json/mcmeta invalid:", bad_json)
print("blue-ish:", [(n, c, t, round(100*c/max(1,t), 2)) for n, c, t in blue])

def arr(name, zf=z):
    return np.array(Image.open(io.BytesIO(zf.read(name))).convert("RGBA")).astype(np.float32)

print("\n-- glint --")
for n in ("item", "armor"):
    p = f"assets/minecraft/textures/misc/enchanted_glint_{n}.png"
    a = arr(p)[..., :3]
    L = 0.299*a[..., 0] + 0.587*a[..., 1] + 0.114*a[..., 2]
    o = arr(p, zo)[..., :3]
    Lo = 0.299*o[..., 0] + 0.587*o[..., 1] + 0.114*o[..., 2]
    blue_px = int(((a[..., 2] > a[..., 1]+12) & (a[..., 2] > a[..., 0]+25) & (a[..., 1] >= a[..., 0]-5)).sum())
    print(f"  {n:6s} mean {Lo.mean():.1f} -> {L.mean():.1f} | max {Lo.max():.0f} -> {L.max():.0f} | "
          f"bright>200 {100*np.mean(L>200):.1f}% | blue px {blue_px}")

print("\n-- dirt / grass --")
for n in ("dirt", "coarse_dirt", "grass_block_side", "grass_block_side_overlay"):
    p = f"assets/minecraft/textures/block/{n}.png"
    a = arr(p); m = a[..., 3] > 0
    rgb = a[..., :3]
    L = 0.299*rgb[..., 0] + 0.587*rgb[..., 1] + 0.114*rgb[..., 2]
    # tiling: wrap edge differences vs mean interior difference
    edge = np.abs(rgb[:, 0] - rgb[:, -1]).mean()

    def d(a_, b_):
        return np.abs(a_ - b_).mean()
    interior = np.mean([d(rgb[:, i], rgb[:, i+1]) for i in range(15)])
    print(f"  {n:26s} b>r px {int((rgb[...,2] > rgb[...,0])[m].sum()):3d} | lum {L[m].min():5.0f}-{L[m].max():5.0f} | "
          f"wrap col {edge:.1f} vs interior {interior:.1f}")

print("\n-- stone --")
a = arr("assets/minecraft/textures/block/stone.png")[..., :3]
o = arr("assets/minecraft/textures/block/stone.png", zo)[..., :3]
print(f"  changed px {int((a != o).any(-1).sum())}/256 | max |b-r| {int(np.abs(a[...,2]-a[...,0]).max())}")

print("\n-- mace --")
a = arr("assets/minecraft/textures/item/mace.png")
m = a[..., 3] > 8
rgb = a[..., :3]/255.0
hsv = np.array([colorsys.rgb_to_hsv(*p) for p in rgb[m]])
L = 0.299*a[..., 0] + 0.587*a[..., 1] + 0.114*a[..., 2]
print(f"  visible px {int(m.sum())} | lum min {L[m].min():.0f} | sat mean {hsv[:,1].mean():.2f} | "
      f"grey px (sat<0.12) {100*np.mean(hsv[:,1] < 0.12):.0f}% | violet px (hue 0.7-0.85) {100*np.mean((hsv[:,0] > 0.70) & (hsv[:,0] < 0.85)):.0f}%")
mp = "assets/minecraft/models/item/mace.json"
print("  model:", mp in names, json.loads(z.read(mp))["parent"] if mp in names else "-")

print("\n-- unchanged vs v14 --")
for n in ["pack.png", "pack.mcmeta",
          "assets/minecraft/textures/gui/title/background/panorama_overlay.png",
          "assets/minecraft/textures/block/glowstone.png",
          "assets/minecraft/textures/block/obsidian.png",
          "assets/minecraft/textures/item/trident.png",
          "assets/minecraft/textures/entity/trident.png",
          "assets/minecraft/textures/gui/container/inventory.png",
          "assets/minecraft/textures/item/elytra.png"]:
    same = hashlib.sha256(z.read(n)).hexdigest() == hashlib.sha256(zo.read(n)).hexdigest()
    print(f"  {n.split('/')[-1]:24s} {'SAME' if same else 'CHANGED'}")
print("CIT leftovers:", [n for n in names if any(k in n.lower() for k in ("cit/", "citresewn", "blast_protection"))])
