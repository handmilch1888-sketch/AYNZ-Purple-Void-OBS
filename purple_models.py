#!/usr/bin/env python3
"""3D item models for J7YX 200 Special (Mace + Trident, 1.21.11 format).

Both items are rebuilt as real cuboid geometry: the vanilla flat icon is
replaced by a model made of boxes with their own UVs, so the weapon has depth
in the hand, on the ground and in the hotbar.  The item definitions point at
these models for every context, so no "special" renderer is involved.
"""
from __future__ import annotations

import numpy as np
from PIL import Image

from purple_core import (DEEP, LAVENDER, LILA, PURPLE, ROYAL, SILVER,
                         SILVER_HI, VOID0, VOID1)


# --------------------------------------------------------------------------- #
# Textures -- small material atlases the boxes sample from
# --------------------------------------------------------------------------- #
def _noise(seed, size=16, freq=3):
    rng = np.random.default_rng(seed)
    base = rng.random((freq, freq)).astype(np.float32)
    img = Image.fromarray((base * 255).astype(np.uint8), "L").resize((size, size),
                                                                     Image.BILINEAR)
    return np.array(img).astype(np.float32) / 255.0


def _metal(region, ramp, seed):
    n = _noise(seed)
    h = w = 16
    out = np.zeros((h, w, 3), np.float32)
    idx = np.clip((n * (len(ramp) - 1) * 0.9 + 0.3).astype(int), 0, len(ramp) - 1)
    for i, c in enumerate(ramp):
        out[idx == i] = c
    region[0:16, 0:16] = out
    return region


def mace_texture() -> Image.Image:
    img = np.zeros((32, 32, 3), np.float32)
    # top-left: faceted head metal (lavender <-> royal violet)
    _metal(img, [(46, 30, 74), (72, 46, 112), (104, 66, 158), (140, 96, 202),
                 (178, 138, 236), (216, 196, 252)], seed=5)
    # top-right: wrapped handle
    handle = np.zeros((16, 16, 3), np.float32)
    for y in range(16):
        for x in range(16):
            band = (y // 3) % 2
            handle[y, x] = (58, 38, 84) if band else (34, 22, 52)
    for y in (0, 15):
        handle[y, :] = SILVER
    handle[7:9, :] = (122, 86, 178)
    img[0:16, 16:32] = handle
    # bottom-left: silver accents
    acc = np.full((16, 16, 3), 0)
    acc[:, :] = (150, 146, 168)
    acc[0:16, 0:3] = SILVER_HI
    img[16:32, 0:16] = acc
    # bottom-right: tip / glow material
    glow = np.full((16, 16, 3), 0)
    glow[:, :] = (168, 128, 232)
    glow[0:16, 0:4] = (226, 210, 252)
    img[16:32, 16:32] = glow
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB").convert("RGBA")


def trident_texture() -> Image.Image:
    img = np.zeros((32, 32, 3), np.float32)
    # top-left: prong steel (violet metal, bright edge)
    _metal(img, [(40, 26, 66), (66, 42, 104), (98, 62, 150), (134, 92, 196),
                 (176, 136, 234), (222, 206, 252)], seed=9)
    # top-right: shaft, dark with a fine violet grain
    shaft = np.zeros((16, 16, 3), np.float32)
    rng = np.random.default_rng(11)
    for y in range(16):
        for x in range(16):
            v = rng.random()
            shaft[y, x] = (40 + 18 * v, 26 + 14 * v, 62 + 24 * v)
    shaft[0:16, 6:8] = (86, 56, 128)
    img[0:16, 16:32] = shaft
    # bottom-left: silver band
    acc = np.full((16, 16, 3), 0)
    acc[:, :] = (176, 172, 196)
    acc[:, 0:2] = SILVER_HI
    img[16:32, 0:16] = acc
    # bottom-right: glowing tip material
    tip = np.full((16, 16, 3), 0)
    tip[:, :] = (196, 158, 250)
    tip[0:16, 0:5] = (238, 230, 255)
    img[16:32, 16:32] = tip
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB").convert("RGBA")


# --------------------------------------------------------------------------- #
# Model building blocks
# --------------------------------------------------------------------------- #
def box(frm, to, faces, rotation=None):
    el = {"from": [round(v, 2) for v in frm], "to": [round(v, 2) for v in to]}
    if rotation:
        el["rotation"] = rotation
    el["faces"] = {}
    for f, tex in faces.items():
        el["faces"][f] = {"uv": list(tex["uv"]), "texture": tex["tex"]}
        if tex.get("rotation"):
            el["faces"][f]["rotation"] = tex["rotation"]
    return el


def all_faces(tex: str, uv):
    return {f: {"uv": uv, "tex": tex} for f in ("north", "south", "east", "west", "up", "down")}


def mace_model() -> dict:
    head = all_faces("#head", [0, 0, 16, 16])
    handle = all_faces("#grip", [16, 0, 32, 16])
    accent = all_faces("#accent", [0, 16, 16, 32])
    glow = all_faces("#glow", [16, 16, 32, 32])
    elements = [
        box([6.6, 0.0, 6.6], [9.4, 8.0, 9.4], handle),          # shaft
        box([5.8, 1.6, 5.8], [10.2, 3.0, 10.2], accent),        # grip band
        box([5.8, 6.4, 5.8], [10.2, 7.6, 10.2], accent),        # upper band
        box([3.6, 8.0, 3.6], [12.4, 10.6, 12.4], head),         # head base
        box([4.2, 10.6, 4.2], [11.8, 14.4, 11.8], head),        # head body
        box([6.2, 14.4, 6.2], [9.8, 16.2, 9.8], head),          # crown
        box([7.4, 16.2, 7.4], [8.6, 17.2, 8.6], glow),          # void core tip
    ]
    display = {
        "thirdperson_righthand": {"rotation": [0, -90, 55], "translation": [0, 4.0, 1], "scale": [1, 1, 1]},
        "thirdperson_lefthand": {"rotation": [0, 90, -55], "translation": [0, 4.0, 1], "scale": [1, 1, 1]},
        "firstperson_righthand": {"rotation": [0, -90, 25], "translation": [0, 3, 0.8], "scale": [0.9, 0.9, 0.9]},
        "firstperson_lefthand": {"rotation": [0, 90, -25], "translation": [0, 3, 0.8], "scale": [0.9, 0.9, 0.9]},
        "gui": {"rotation": [18, -38, 0], "translation": [0, 0, 0], "scale": [0.72, 0.72, 0.72]},
        "ground": {"rotation": [0, 45, 0], "translation": [0, 2, 0], "scale": [0.45, 0.45, 0.45]},
        "fixed": {"rotation": [0, 45, 0], "translation": [0, 0, 0], "scale": [0.7, 0.7, 0.7]},
    }
    return {"textures": {"particle": "minecraft:item/mace",
                         "head": "minecraft:item/mace_3d",
                         "grip": "minecraft:item/mace_3d",
                         "accent": "minecraft:item/mace_3d",
                         "glow": "minecraft:item/mace_3d"},
            "elements": elements, "display": display}


def trident_model() -> dict:
    prong = all_faces("#prong", [0, 0, 16, 16])
    shaft = all_faces("#shaft", [16, 0, 32, 16])
    accent = all_faces("#accent", [0, 16, 16, 32])
    tip = all_faces("#tip", [16, 16, 32, 32])
    elements = [
        box([7.2, 0.0, 7.2], [8.8, 13.0, 8.8], shaft),            # shaft
        box([6.9, 2.0, 6.9], [9.1, 3.2, 9.1], accent),            # lower band
        box([6.9, 10.6, 6.9], [9.1, 11.8, 9.1], accent),          # upper band
        box([4.4, 12.6, 6.6], [11.6, 14.0, 9.4], prong),          # crossbar
        box([7.2, 14.0, 7.2], [8.8, 17.6, 8.8], prong),           # centre prong
        box([7.5, 17.6, 7.5], [8.5, 19.0, 8.5], tip),             # centre tip
        box([4.4, 14.0, 7.0], [6.0, 17.0, 9.0], prong),           # left prong
        box([4.7, 17.0, 7.3], [5.7, 18.2, 8.7], tip),             # left tip
        box([10.0, 14.0, 7.0], [11.6, 17.0, 9.0], prong),         # right prong
        box([10.3, 17.0, 7.3], [11.3, 18.2, 8.7], tip),           # right tip
        box([7.6, 11.2, 7.6], [8.4, 12.6, 8.4], tip),             # socket glow
    ]
    display = {
        "thirdperson_righthand": {"rotation": [0, 60, 0], "translation": [3, 12, -2], "scale": [0.85, 0.85, 0.85]},
        "thirdperson_lefthand": {"rotation": [0, 60, 0], "translation": [3, 12, 12], "scale": [0.85, 0.85, 0.85]},
        "firstperson_righthand": {"rotation": [0, -90, 25], "translation": [-1, 10, 1], "scale": [0.8, 0.8, 0.8]},
        "firstperson_lefthand": {"rotation": [0, 90, -25], "translation": [1, 10, 1], "scale": [0.8, 0.8, 0.8]},
        "gui": {"rotation": [15, -30, -5], "translation": [0, 0, 0], "scale": [0.62, 0.62, 0.62]},
        "ground": {"rotation": [0, 45, 0], "translation": [0, 2, 0], "scale": [0.42, 0.42, 0.42]},
        "fixed": {"rotation": [0, 180, 0], "translation": [0, 0, 0], "scale": [0.5, 0.5, 0.5]},
    }
    return {"textures": {"particle": "minecraft:item/trident",
                         "prong": "minecraft:item/trident_3d",
                         "shaft": "minecraft:item/trident_3d",
                         "accent": "minecraft:item/trident_3d",
                         "tip": "minecraft:item/trident_3d"},
            "elements": elements, "display": display}


def item_definition(model: str) -> dict:
    return {"model": {"type": "minecraft:model", "model": model}}
