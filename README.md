# AYNZ-Purple-Void-OBS

**J7YX 100 Follower Pack** — Minecraft Java Edition **1.21.11** resource pack.
Made by **PARZ1WAL**.

## Deliverables

| File | Description |
|---|---|
| `J7YX_100_Follower_Pack_1.21.11.zip` | Installable resource pack (**292 files**, ~1.5 MiB) — drop into `.minecraft/resourcepacks/`, do not unzip |
| `IMPLEMENTATION_PLAN.md` | Technical spec: colour system, feature details, verification, the pack/OptiFine/mod split |
| `build_pack.py` | Deterministic generator — rebuilds every asset from the Vanilla 1.21.11 assets |
| `preview_inventory.png` | Rendered preview of the finished inventory + Totem |
| `preview_fire.png` | Blue Low Fire — 12 animation frames at block scale (the same texture drives ground fire and the burning overlay) |
| `preview_anchor.png` | Respawn anchor — all five charge states, underside, unlit top and four frames of the animated top |
| `preview_blocks_p4.png` | The reworked blocks, each tiled 2×2 so the tiling seams are visible |
| `preview_items_p4.png` | Netherite set, mace, elytra, wind charge, ender pearl, both golden apples |

## Contents

**GUI** — icy-blue inventory and container GUI family, grey→icy-blue palette remap at
locked native 256×256, dark slate player box, silver-white bevels, metallic `A7YZ`
branding with widened letter spacing at `(98, 59)`, cleared recipe-book button,
themed recipe-book panel.

**Gameplay** — custom **blue Low Fire** (authored icy-blue flame, 37.5% of the block,
same texture drives ground fire *and* the burning overlay), Low Shield (first-person
transforms), Small Totem Pop (`fixed` transform), custom ice-blue enchantment glint for
items *and* armour (re-authored: ~2.4× the bright coverage of v3, denser texture for the
armour glint so it reads on worn armour in third person), blue-eyed Totem of Undying
(exactly 8 pixels).

**World** — authored (not re-quantised) stone, deepslate, dirt and grass block,
custom **ice-blue glowstone**, custom **respawn anchor** built from the supplied
reference (7 faces + 32-frame animated top), obsidian in a violet-black base with
three clearly distinct ice-blue steps, cleaned cobblestone/stone-brick families,
bedrock with navy details, glass with transparency intact, cleaner cobweb, icy End
Crystal entity (held icon untouched).

**Items** — full-length Vanilla swords and tools with subtle polish, the **complete
netherite set (16 models)** on one cohesive cold-metal ramp, mace, trident, golden
apple, **custom enchanted golden apple** (own texture + model override), icy XP
bottle, brighter ender pearl, crisp ice-blue wind charge, **elytra** in white/silver/
ice (item, broken item and the entity wing texture).

**Atmosphere** — the uploaded title artwork used **byte-for-byte** as the title
background, reduced explosion particles, toned hit/crit particles.

## Explicitly not included

* **Fullbright** — not added.
* **Wool, ores, water, lava** — untouched by request.
* **Block-break particle removal / crystal-only explosion culling** — not possible in a
  pure resource pack; §5–§6 of the implementation plan contain a concrete Fabric plan.
* **Full custom sky** — needs OptiFine or FabricSkyBoxes; the artwork and an OptiFine
  config are shipped in `optifine/sky/world0/` and `textures/environment/j7yx_sky.png`.

## Build

```bash
python3 build_pack.py
```

Requires `pillow` and `numpy`, plus the extracted 1.21.11 client assets at
`/tmp/vanilla-1.21.11/assets/minecraft`.

## Recommended settings

* Menu Background Blur → **0 %** (otherwise the title artwork is blurred).
* GUI Scale → **2 or 3**.
