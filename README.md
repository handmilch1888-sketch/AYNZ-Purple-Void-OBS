# AYNZ-Purple-Void-OBS

**J7YX 100 Follower Pack** — Minecraft Java Edition **1.21.11** resource pack.
Made by **PARZ1WAL**. Current build: **v9** — the respawn anchor is a literal 1:1
slice of the supplied strip and the inventory branding is the supplied transparent
**J7YX** lettering. Everything else (sky, both 32 × 32 apples, blocks, GUI, items)
is unchanged from v8 — see [What changed in v9](#what-changed-in-v9).

## Deliverables

| File | Description |
|---|---|
| `J7YX_100_Follower_Pack_1.21.11.zip` | Installable resource pack (**282 files**, **2 135 871 B** / 2.04 MiB) — drop into `.minecraft/resourcepacks/`, do not unzip |
| `IMPLEMENTATION_PLAN.md` | Technical spec: colour system, feature details, verification, the pack/OptiFine/mod split |
| `build_pack.py` | Deterministic generator — rebuilds every asset from the Vanilla 1.21.11 assets |
| `preview_inventory.png` | Rendered preview of the finished inventory + Totem |
| `preview_fire.png` | Blue Low Fire — 12 animation frames at block scale (the same texture drives ground fire and the burning overlay) |
| `preview_anchor.png` | Respawn anchor — all five charge states, underside, unlit top and four frames of the animated top |
| `preview_blocks_p4.png` | The reworked blocks, each tiled 2×2 so the tiling seams are visible |
| `preview_items_p4.png` | Netherite set, mace, elytra, wind charge, ender pearl, both golden apples |
| `preview_apples.png` | Golden apple vs. enchanted golden apple (v8: both 32 × 32, 1:1 from the references) |
| `preview_sky.png` | The rebuilt v8 sky cube map — all six faces, as they sit in `sky1.png` |
| `preview_blocks_p7.png` | Stone, glowstone, deepslate side and top (v7) |
| `backup/J7YX_100_Follower_Pack_1.21.11_v7.zip` | Backup of the previous version (v7, 2 291 907 B) |
| `backup/J7YX_100_Follower_Pack_1.21.11_v6.zip` | Older backup |
| `backup/J7YX_100_Follower_Pack_1.21.11_v5.zip` | Older backup |
| `backup/J7YX_100_Follower_Pack_1.21.11_v4.zip` | Older backup (also in git history, `2139ad8`) |
| `assets/minecraft/optifine/sky/world0/` | J7YX Ice-Blue Space cubemap, 6 × 384 px faces (OptiFine / Skyboxify) |
| `assets/minecraft/mcpatcher/sky/world0/` | The same cubemap on the classic MCPatcher path |
| `restore/v3/` | The exact v3 files that v5 rolls back to, kept so the build stays reproducible |

## Contents

**GUI** — icy-blue inventory and container GUI family, grey→icy-blue palette remap at
locked native 256×256, dark slate player box, silver-white bevels, the supplied transparent
`J7YX` lettering at the old block's position — 21 px cap height, same baseline,
centred over `x 96…168` so it touches nothing — cleared recipe-book button,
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
a **respawn anchor sliced 1:1 out of the supplied strip** (side0–side3, the filled
top for charge 1–4, the bottom crack plate; charge 4 repeats side3 because the
strip has four sides, and the unlit top is the pack's own), obsidian rolled back to the
previous version, cleaned cobblestone/stone-brick families, bedrock with navy
details, glass with transparency intact, cleaner cobweb, icy End Crystal entity
(held icon untouched).

**Items** — full-length Vanilla swords and tools with subtle polish, netherite /
mace / wind charge rolled back to the previous versions, trident,
**golden apple** and **enchanted golden apple** re-transcribed 1:1 from the original
references at **32 × 32** (the only two 32 px textures in the pack — the rest stays
16 × 16; warm gold body, brown stem, the enchanted one with its closed purple rim and
lavender flecks, plus its own model override), icy XP bottle, brighter ender pearl,
**elytra** in white/silver/ice (item, broken item and the entity wing texture).

**Atmosphere** — the uploaded title artwork used **byte-for-byte** as the title
background, reduced explosion particles, toned hit/crit particles, and a
**rebuilt custom sky** (dark space, ice-blue nebulae, 1 500 procedurally placed
stars) that is seamless across all six cube faces and all twelve edges — no dark
wedges, no colour steps, no egg-box pattern.

## What changed in v9

| # | Subject | Change |
|---|---|---|
| 1 | Respawn anchor | The supplied strip is sliced into six 16 × 16 tiles (3 px inset, box-averaged 1:1) → `side0`, `side1`, `side2`, `side3`, `top`, `bottom`. `side4` repeats `side3` (the strip has four side states, Vanilla asks for five). `top_off` is not in the strip and keeps the pack's unlit plate. |
| 2 | Inventory branding | The supplied transparent `J7YX` lettering replaces `A7YZ`: cropped to its ink box, scaled to the same 21 px cap height, centred on the old block and bottom-aligned to the same baseline (rows 59–79). No white box — the alpha channel is used as delivered. |

## What changed in v8

v8 keeps v7 as its base. Only the subjects below were touched — everything else is
either byte-identical or the same pixels in a smaller PNG file.

| # | Subject | Change |
|---|---|---|
| 1 | Golden apple, enchanted golden apple | Both rebuilt at **32 × 32** as a 1:1 transcription of the two references (15-tone palette, no invented shading). The two designs stay separate. |
| 2 | Sky cube map | Rebuilt with a new seam blend and latitude floor, a vertical de-pinch of the polar rows and 1 500 true 3-D-projected stars. Seamless on every edge and corner. |
| 3 | Respawn anchor | Sides, top, top-off and bottom re-sampled from the reference sheet; static top/bottom; charge states only ever get brighter. |
| 4 | Inventory GUI | Branding renamed **A7YZ → J7YZ**, same font size, spacing, baseline and ice-blue style. Only the inventory sheet changes; every other container GUI is untouched. |
| 5 | Every PNG | Lossless recompression (`optimize`, deflate level 9, pixel-identical verification). Saves 276 KiB. |

Net effect: **−156 036 B (−6.8 %)** against v7 with no quality loss — faster to
load, and no visual regression.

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
* For the sky, **OptiFine** or **Fabric + Skyboxify** is required; a performance
  mod such as **G1axFixer** is recommended for framerate, but is *not* part of the
  pack and does not change how it looks.
