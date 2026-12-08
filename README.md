# AYNZ-Purple-Void-OBS

**J7YX 100 Follower Pack** — Minecraft Java Edition **1.21.11** resource pack.
Made by **PARZ1VAL**.

## Deliverables

| File | Description |
|---|---|
| `J7YX_100_Follower_Pack_1.21.11.zip` | Installable resource pack (260 files) — drop into `.minecraft/resourcepacks/`, do not unzip |
| `IMPLEMENTATION_PLAN.md` | Technical spec: colour system, feature details, verification, the pack/OptiFine/mod split |
| `build_pack.py` | Deterministic generator — rebuilds every asset from the Vanilla 1.21.11 assets |
| `preview_inventory.png` | Rendered preview of the finished inventory + Totem |
| `preview_fire.png` | Blue Low Fire — 12 animation frames at block scale (the same texture drives ground fire and the burning overlay) |

## Contents

**GUI** — icy-blue inventory and container GUI family, grey→icy-blue palette remap at
locked native 256×256, dark slate player box, silver-white bevels, metallic `A7YZ`
branding at `(100, 59)`, cleared recipe-book button, themed recipe-book panel.

**Gameplay** — custom **blue Low Fire** (authored icy-blue flame, 37.5% of the block,
same texture drives ground fire *and* the burning overlay), Low Shield (first-person
transforms), Small Totem Pop (`fixed` transform), custom white/icy-blue enchantment
glint for items *and* armor, blue-eyed Totem of Undying (exactly 8 pixels).

**World** — cleaned stone / deepslate / cobblestone / dirt families, obsidian with
subtle icy highlights, bedrock with navy details, glass with transparency intact,
cleaner cobweb, icy End Crystal entity (held icon untouched).

**Items** — full-length Vanilla swords and tools with subtle polish, mace, trident,
golden apple, icy XP bottle, blue ender pearl, wind charge.

**Atmosphere** — 1920×1080 supersampled title background, reduced explosion particles,
toned hit/crit particles.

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

* Menu Background Blur → **OFF** (otherwise the title artwork is blurred).
* GUI Scale → **2 or 3**.
