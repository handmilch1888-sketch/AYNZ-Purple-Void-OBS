#!/usr/bin/env python3
"""Static QA for the v14 ZIP."""
import hashlib, io, json, zipfile
from pathlib import Path
import numpy as np
from PIL import Image

ZIP, OLD = "J7YX_200_Special_v14_1.21.11.zip", "J7YX_200_Special_v13_1.21.11.zip"
z, zo = zipfile.ZipFile(ZIP), zipfile.ZipFile(OLD)
names = z.namelist()
raw = open(ZIP, "rb").read()
print(f"zip: {ZIP} | {len(names)} entries | {len(raw)} B | testzip={z.testzip()}")
print("sha256:", hashlib.sha256(raw).hexdigest())

png_bad, json_bad, blue = [], [], []
for n in names:
    if n.endswith(".png"):
        try:
            im = Image.open(io.BytesIO(z.read(n))); im.load()
        except Exception as e:
            png_bad.append((n, str(e))); continue
        a = np.array(im.convert("RGBA")).astype(np.int16)
        al = a[..., 3]; mx = a[..., :3].max(-1); mn = a[..., :3].min(-1)
        m = (al > 40) & ((mx - mn) > 35) & (a[..., 2] > a[..., 1] + 12) & (a[..., 2] > a[..., 0] + 25) & (a[..., 1] >= a[..., 0] - 5)
        if m.any():
            blue.append((n, int(m.sum()), int((al > 40).sum())))
    elif n.endswith((".json", ".mcmeta")):
        try:
            json.loads(z.read(n))
        except Exception as e:
            json_bad.append((n, str(e)))
print("png invalid:", png_bad)
print("json/mcmeta invalid:", json_bad)
print("blue-ish:", [(n, c, t, round(100*c/max(1, t), 2)) for n, c, t in blue])

cit = [n for n in names if any(k in n.lower() for k in ("cit/", "citresewn", "blast_protection", "optifine", "mcpatcher"))]
print("cit/optifine leftovers in pack:", cit)
print("extras/cit_resewn exists:", Path("extras/cit_resewn").exists())
print("CIT zip exists:", Path("J7YX_BlastProtection_CIT_1.21.11.zip").exists())

print("\n-- unchanged vs v13 --")
for n in ["pack.png", "pack.mcmeta",
          "assets/minecraft/textures/gui/title/background/panorama_overlay.png",
          "assets/minecraft/textures/block/glowstone.png",
          "assets/minecraft/textures/item/trident.png",
          "assets/minecraft/textures/block/obsidian.png",
          "assets/minecraft/textures/gui/container/inventory.png"]:
    same = hashlib.sha256(z.read(n)).hexdigest() == hashlib.sha256(zo.read(n)).hexdigest()
    print(f"  {n.split('/')[-1]:24s} {'SAME' if same else 'CHANGED'}")

def vis_rgb(path, zf=z):
    a = np.array(Image.open(io.BytesIO(zf.read(path))).convert("RGBA")).astype(np.float32)
    return a, a[..., 3] > 8

print("\n-- item / glint metrics --")
a, m = vis_rgb("assets/minecraft/textures/item/mace.png")
lum = 0.299*a[..., 0] + 0.587*a[..., 1] + 0.114*a[..., 2]
print(f"  mace: min lum {lum[m].min():.0f} (no near-black wedge), mean {lum[m].mean():.0f}, "
      f"violet share {100*np.mean((a[..., 2][m] > a[..., 1][m]) & (a[..., 0][m] > a[..., 1][m])):.0f}%")
e, me = vis_rgb("assets/minecraft/textures/entity/trident.png")
lum_e = 0.299*e[..., 0] + 0.587*e[..., 1] + 0.114*e[..., 2]
print(f"  entity/trident: {e.shape[1]}x{e.shape[0]} opaque px {int(me.sum())}, "
      f"mean lum {lum_e[me].mean():.0f}, semi-transparent px {int(((e[..., 3] > 0) & (e[..., 3] < 255)).sum())}")
g = np.array(Image.open(io.BytesIO(z.read("assets/minecraft/textures/misc/enchanted_glint_item.png"))).convert("RGB")).astype(np.float32)
gl = (0.299*g[..., 0] + 0.587*g[..., 1] + 0.114*g[..., 2])
print(f"  glint item: max {gl.max():.0f}, mean {gl.mean():.0f}, "
      f"bright px (>180) {100*np.mean(gl > 180):.1f}% (thin lines), blue px {int(((g[..., 2] > g[..., 1]+12) & (g[..., 2] > g[..., 0]+25) & (g[..., 1] >= g[..., 0]-5)).sum())}")
ga = np.array(Image.open(io.BytesIO(z.read("assets/minecraft/textures/misc/enchanted_glint_armor.png"))).convert("RGB")).astype(np.float32)
gla = (0.299*ga[..., 0] + 0.587*ga[..., 1] + 0.114*ga[..., 2])
print(f"  glint armor: max {gla.max():.0f}, mean {gla.mean():.0f}, bright px {100*np.mean(gla > 180):.1f}%")

print("\n-- blocks --")
for n in ["dirt", "coarse_dirt", "grass_block_side", "grass_block_side_overlay"]:
    a, m = vis_rgb(f"assets/minecraft/textures/block/{n}.png")
    rgb = a[..., :3][m] / 255.0
    h = np.array([[x for x in (__import__("colorsys").rgb_to_hsv(*p)[0],)][0] for p in rgb])
    print(f"  {n:26s} mean hue {h.mean()*360:5.0f}°  lum {(0.299*rgb[:,0]+0.587*rgb[:,1]+0.114*rgb[:,2]).mean()*255:5.0f}")
