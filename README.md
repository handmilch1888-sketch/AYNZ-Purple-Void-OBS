# J7YX 200 SPECIAL

**Purple Void Clean PvP — Minecraft Java Edition 1.21.11 resource pack.**
The full purple redesign of the J7YX project, built on top of the existing pack
(not a fresh start): every texture that used to be ice-blue now lives in one
violet palette, and the pack grew a 3D mace, a 3D trident, custom stone,
deepslate, obsidian and glowstone, a new glint, a redesigned inventory with the
J7YX wordmark, a new title screen and a new cover.

* **Build:** `python3 build_v10.py` → `J7YX_200_Special_1.21.11.zip`
* **Base:** the previous build (`J7YX_100_Follower_Pack_1.21.11.zip`), unpacked
  and redesigned in place; nothing outside the pack is touched
* **Files:** 289 · **Pack format:** 75 (1.21.11)

---

## Palette

| role | colour |
|---|---|
| void | `#0C0914` → `#22162F` |
| deep violet | `#34204F` |
| royal purple | `#543486` |
| purple | `#7C4AC4` |
| lila | `#A270E4` |
| lavender | `#C8A8F8` |
| silver | `#C4C4D6` / `#ECECF8` |

Everything blue, cyan, ice-blue or silver-blue in the old build is mapped into
this range by one global pass (`purple_core.purple_shift_array`). The check
`qa_v10.py` scans **every** PNG in the pack for saturated cyan/blue pixels —
result: **0**.

---

## What changed in v11

| area | change |
|---|---|
| Totem | vanilla-gold body, four-pixel lila eyes (white / pink-lilac / pink-lilac / dark lila) |
| Apples | amber "unconventional" gold plus a green leaf with a pink-green accent; OP gap keeps its purple rim and stem |
| Obsidian | the purple stripe is removed, clean void base stays |
| Stone / Grass | very light calm stone, cleaner greener grass top; dirt, gravel and the brick family untouched |
| Cobweb | clean square web, white lines on transparent |
| Sky | new seamless 3D nebula cubemap — measured seam difference **0.0/255** on all 8 cube edges |
| Trident / Apples | smaller in the hand via display transforms (hotbar unchanged) |
| Glint | item mid, armour ~45 % stronger |
| Inventory | new supplied J7YX script logo in the branding slot |
| Home | supplied nebula background, **no custom text** |
| Cover | supplied cover art, palette cleaned of navy pixels |
| Recipe book | book button fully transparent |
| Sound | shield break louder/pitch-shifted (vanilla samples, no new audio) |

Not possible with a plain pack (documented, not faked): Blast-Protection-only red
armour, per-item glint strength, and a true small totem pop separate from the totem
texture. The sky needs OptiFine or Fabric + Skyboxify.

## What changed against the previous build

192 files changed, 7 added, 0 removed.

### Blocks (32 files)
* `stone`, `smooth_stone` — new, drawn from scratch on a seam-free periodic
  noise field: near-uniform grey with a violet cast and a few discreet
  lavender flecks.
* `deepslate`, `deepslate_top` — new: dark violet, vertical grain on the sides,
  one quiet energy vein that wraps with the texture.
* `obsidian` — new "clean void": near-black violet base, one smooth wrapping
  vein, no bright spots that flicker while running.
* `glowstone` — new: four purple panels with dark separators and one bright
  core each.
* `stone_bricks`, `cobblestone`, `mossy_*`, `cracked_*`, `chiseled_*`,
  `deepslate_bricks`, `deepslate_tiles`, `cobbled_deepslate`,
  `polished_deepslate`, `bedrock` — structure kept, recoloured onto the new
  stone/deepslate ramps so the whole stone family matches.
* fire, anchor, glass, cobweb, grass, dirt and the rest were not redrawn —
  they only went through the purple remap.

### Items (30 files)
* Totem of Undying — purple body, four lila eye pixels per eye area with silver
  sparkles; the silhouette is untouched.
* Enchanted Golden Apple — purple stem, two silver rim sparks, gold body kept;
  the plain Golden Apple stays gold and untouched.
* Mace + Trident — **new 3D models** (`models/item/mace.json`,
  `trident.json`, `items/*.json` definitions, 32 × 32 material atlases).
  Seven boxes for the mace (stepped, faceted head, wrapped grip), eleven for the
  trident (shaft, two bands, crossbar, three prongs with tips, socket glow).
  Both are plain `minecraft:model` models, so they render in the hotbar, in the
  hand and on the ground without any mod.
* everything else (swords, tools, armour items, ender pearl, wind charge,
  elytra, …) — purple remap only.

### GUI (114 files)
* `gui/container/inventory.png` — rebuilt in the deep purple palette, band of
  the old lettering interpolated away, soft purple shimmer, J7YX wordmark in
  the branding slot (20 px cap height, same baseline, no overlap with the
  player box or the panel border).
* every other container sheet, hud sprite and slot icon — purple remap.

### Menu / cover (2 files)
* `pack.png` — new 512 × 512 cover: void gradient, purple glow, J7YX wordmark,
  "200 SPECIAL", silver frame.
* `gui/title/background/panorama_overlay.png` — new title background with
  **"Home Sweet Home"**.
* `pack.mcmeta` — "J7YX 200 SPECIAL / Purple Void Clean PvP / Made by Parsival".

### Sky (2 files) and misc
* `optifine/sky/world0/sky1.png` and `mcpatcher/sky/world0/sky1.png` — the
  nebula cubemap is remapped to violet; it stays one and the same image, so all
  six faces and every edge still line up.
* `misc/enchanted_glint_item.png`, `enchanted_glint_armor.png` — new glint:
  snaking purple ribbons from four directions, built from interfering periodic
  wave fields, 32-colour palette.
* `entity/end_crystal/end_crystal.png` — purple, slightly stronger facets.
* `particle/sweep_*.png` (8 frames) — transparent: the attack-swipe arc is
  gone. Explosion, crit, damage and enchanted-hit particles stay.

---

## Performance — what was actually done

* every PNG re-encoded losslessly (pixels verified identical before replacing);
* the title overlay is a 192-colour palette image — visually identical in a
  side-by-side check, ~60 % smaller;
* the glint is a 32-colour palette image;
* the attack-swipe particle frames are fully transparent (no overdraw);
* no extra animations were added, the totem/anchor/fire animation metadata is
  unchanged;
* **ZIP: 1 956 808 B** against 2 291 907 B in v7 (−14.6 %) and 2 138 828 B in
  the previous build (−8.5 %).

No FPS numbers are claimed: a resource pack cannot be benchmarked here, and no
in-game test was possible. If you want more frames, use a performance mod
(e.g. G1axFixer / Sodium) separately — **no mod files are included in the pack**.

---

## Technical limits / honesty

* **Not tested in a Minecraft client.** There is no Minecraft installation in
  this environment. Everything below is a *file* check.
* The glint, fire and anchor animations reuse the exact frame layouts they had
  before; the new glint texture is a single 128 × 128 image, as before.
* `Top-off` of the respawn anchor and the sky keep their previous geometry.
* `models/item/shield_blocking.json` references the vanilla
  `block/dark_oak_planks` texture; that is intentional and resolves against the
  vanilla assets (it is not missing from the pack by mistake).
* The title screen text "Home Sweet Home" is baked into the overlay image. A
  resource pack cannot rename the "Leave Server" button without a language
  override, and that button must keep its function.
* The pack name in the launcher comes from the ZIP file name
  (`J7YX_200_Special_1.21.11`); `pack.mcmeta` carries the display text.

## File checks that were run

`qa_v10.py` verifies: ZIP opens and passes `testzip`, 289 entries, every PNG
decodes, every JSON/`.mcmeta` parses, every model texture reference resolves,
`pack.mcmeta` is `min_format`/`max_format` `[75, 0]`, all textures are 16 × 16
except the two apples (32 × 32) plus the sky, overlay, cover and glint sheets,
and no texture contains saturated cyan/blue pixels.
