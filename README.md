# AYNZ-Purple-Void-OBS

**J7YX 100 Follower Pack** — Minecraft Java Edition **1.21.11** resource pack.
Made by **PARZ1WAL**. Current build: **v7** (targeted pass on sky, stone,
glowstone, both apples and the glint — everything else is byte-identical to v6).

## Deliverables

| File | Description |
|---|---|
| `J7YX_100_Follower_Pack_1.21.11.zip` | Installable resource pack (**282 files**, ~2.1 MiB) — drop into `.minecraft/resourcepacks/`, do not unzip |
| `IMPLEMENTATION_PLAN.md` | Technical spec: colour system, feature details, verification, the pack/OptiFine/mod split |
| `build_pack.py` | Deterministic generator — rebuilds every asset from the Vanilla 1.21.11 assets |
| `preview_inventory.png` | Rendered preview of the finished inventory + Totem |
| `preview_fire.png` | Blue Low Fire — 12 animation frames at block scale (the same texture drives ground fire and the burning overlay) |
| `preview_anchor.png` | Respawn anchor — all five charge states, underside, unlit top and four frames of the animated top |
| `preview_blocks_p4.png` | The reworked blocks, each tiled 2×2 so the tiling seams are visible |
| `preview_items_p4.png` | Netherite set, mace, elytra, wind charge, ender pearl, both golden apples |
| `preview_apples.png` | Golden apple vs. enchanted golden apple (v7: purple rim, brown stem) |
| `preview_sky.png` | The custom sky cubemap — all six faces, as they sit in `sky1.png` |
| `preview_blocks_p7.png` | Stone, glowstone, deepslate side and top (v7) |
| `backup/J7YX_100_Follower_Pack_1.21.11_v6.zip` | Backup of the previous version |
| `backup/J7YX_100_Follower_Pack_1.21.11_v5.zip` | Older backup |
| `backup/J7YX_100_Follower_Pack_1.21.11_v4.zip` | Older backup (also in git history, `2139ad8`) |
| `assets/minecraft/optifine/sky/world0/` | J7YX Ice-Blue Space cubemap, 6 × 384 px faces (OptiFine / Skyboxify) |
| `assets/minecraft/mcpatcher/sky/world0/` | The same cubemap on the classic MCPatcher path |
| `restore/v3/` | The exact v3 files that v5 rolls back to, kept so the build stays reproducible |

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

**World** — **stone** flattened to a near-uniform grey slab (one base tone plus
two ±3 steps, every step isolated — no blobs, no white), a calm dark deepslate
(fine steps, no patches, side and top kept distinct), a calmer dirt and a grass
block with a clean green→brown edge, an **ice-blue glowstone** that is a literal
16 × 16 transcription of the supplied reference (seven fixed blues),
a **strictly mirror-symmetric custom respawn anchor** (7 faces + 32-frame animated
top, five charge states that only ever get brighter), obsidian rolled back to the
previous version, cleaned cobblestone/stone-brick families, bedrock with navy
details, glass with transparency intact, cleaner cobweb, icy End Crystal entity
(held icon untouched).

**Items** — full-length Vanilla swords and tools with subtle polish, netherite /
mace / wind charge rolled back to the previous versions, trident,
**golden apple** and **enchanted golden apple** re-transcribed from the original
references (same silhouette, warm gold body, brown stem; the enchanted one adds a
closed purple rim, plus its own model override), icy XP bottle, brighter ender pearl,
**elytra** in white/silver/ice (item, broken item and the entity wing texture).

**Atmosphere** — the uploaded title artwork used **byte-for-byte** as the title
background, reduced explosion particles, toned hit/crit particles, and a
**rebuilt custom sky** (dark space, ice-blue nebulae, even stars) that is
seamless across all six cube faces.

## Explicitly not included

* **Fullbright** — not added.
* **Wool, ores, water, lava** — untouched by request.
* **Block-break particle removal / crystal-only explosion culling** — not possible in a
  pure resource pack; §5–§6 of the implementation plan contain a concrete Fabric plan.
* **The custom sky needs a skybox-capable client** — OptiFine, or Fabric with
  Skyboxify. The cube map ships in `optifine/sky/world0/` (duplicated on the
  MCPatcher path), so it works with the native OptiFine sky feature instead of a
  mod being *required*; with a plain Vanilla client the pack simply shows the
  Vanilla sky and everything else works unchanged.

## Build

```bash
python3 build_pack.py
```

Requires `pillow` and `numpy`, plus the extracted 1.21.11 client assets at
`/tmp/vanilla-1.21.11/assets/minecraft`.

## Recommended settings

* Menu Background Blur → **0 %** (otherwise the title artwork is blurred).
* GUI Scale → **2 or 3**.
