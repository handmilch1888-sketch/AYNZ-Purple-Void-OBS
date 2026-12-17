#!/usr/bin/env python3
"""Static QA for the v12 ZIP: structure, images, json, ogg, colour drift."""
import hashlib, io, json, sys, zipfile
import numpy as np
from PIL import Image

ZIP = "J7YX_200_Special_v12_1.21.11.zip"
z = zipfile.ZipFile(ZIP)
bad = z.testzip()
names = z.namelist()
print(f"zip: {ZIP} | {len(names)} entries | {len(open(ZIP,'rb').read())} B | testzip={bad}")
print("sha256:", hashlib.sha256(open(ZIP, "rb").read()).hexdigest())

png_bad, json_bad, mcmeta_bad, sizes = [], [], [], {}
blue_files = []
for n in names:
    if n.endswith(".png"):
        try:
            im = Image.open(io.BytesIO(z.read(n)))
            im.load()
        except Exception as e:
            png_bad.append((n, str(e))); continue
        sizes[n] = im.size
        a = np.array(im.convert("RGBA")).astype(np.int16)
        r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
        mx, mn = a[..., :3].max(-1), a[..., :3].min(-1)
        sat = mx - mn
        # "blue" = clearly cyan/blue dominant and visible
        blue = (al > 40) & (sat > 35) & (b > g + 12) & (b > r + 25) & (g >= r - 5)
        n_blue = int(blue.sum())
        if n_blue:
            blue_files.append((n, n_blue, int((al > 40).sum())))
    elif n.endswith(".json") or n.endswith(".mcmeta"):
        try:
            json.loads(z.read(n))
        except Exception as e:
            (json_bad if n.endswith(".json") else mcmeta_bad).append((n, str(e)))

print(f"png invalid: {png_bad}")
print(f"json invalid: {json_bad}")
print(f"mcmeta invalid: {mcmeta_bad}")
print(f"blue-ish files: {[(n, b, t, round(100*b/t,2)) for n, b, t in blue_files]}")

meta = json.loads(z.read("pack.mcmeta"))
print("pack.mcmeta description:", repr(meta["pack"]["description"]))
print("pack format:", meta["pack"]["min_format"], meta["pack"]["max_format"])

ogg = z.read("assets/minecraft/sounds/item/shield/break_j7yx.ogg")
print(f"ogg: {len(ogg)} B | header={ogg[:4].hex()}")
import soundfile as sf
data, sr = sf.read(io.BytesIO(ogg))
print(f"ogg decoded: {len(data)} samples @ {sr} Hz = {len(data)/sr*1000:.0f} ms | peak {np.abs(data).max():.2f}")
print("sounds.json:", json.dumps(json.loads(z.read("assets/minecraft/sounds.json")), indent=0)[:400])

need = ["assets/minecraft/textures/item/trident.png.mcmeta",
        "assets/minecraft/models/item/trident_in_hand.json",
        "assets/minecraft/textures/gui/title/minecraft.png",
        "assets/minecraft/textures/environment/clouds.png"]
print("present:", {n: n in names for n in need})
gone = ["assets/minecraft/items/mace.json", "assets/minecraft/models/item/mace.json",
        "assets/minecraft/items/trident.json", "assets/minecraft/models/item/trident.json",
        "assets/minecraft/models/item/golden_apple.json",
        "assets/minecraft/optifine/sky/world0/sky1.png",
        "assets/minecraft/mcpatcher/sky/world0/sky1.png"]
print("removed:", {n: n not in names for n in gone})
nont16 = sorted({(n, s) for n, s in sizes.items() if s[0] != 16 or s[1] != 16})
print(f"non-16^2 textures: {len(nont16)}")
for n, s in nont16:
    print("   ", n, s)
