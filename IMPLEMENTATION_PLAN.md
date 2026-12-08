# J7YX 100 Follower Pack — Implementation Plan & Technical Specification

**Target:** Minecraft Java Edition **1.21.11** (resource pack format `75.0`)
**Deliverable:** `J7YX_100_Follower_Pack_1.21.11.zip` (292 files, ~1.5 MiB)
**Generator:** `build_pack.py` (deterministic, re-runnable)
**Creator credit:** Made by **PARZ1WAL**

> **v4 — update, not a rewrite.** Every v1/v2/v3 asset is preserved unless a
> specific item below says it changed. File diff v3 → v4: **0 removed, 29 added,
> 21 modified**. The Totem texture, End Crystal, pack icon, ZIP filename and the
> whole GUI layout are untouched.

---

## 1. What this version changed

Phase 4 (v4) is the "vollständige Überarbeitung" pass. Full detail per element in
§8; this is the summary.

| # | Element | v4 change |
|---|---|---|
| 2 | **Title screen** | Upload `image-6.png` used **byte-for-byte** as `panorama_overlay.png` — no regeneration, no resize, no sharpening. |
| 3 | **Description** | Old multi-line text deleted; only `Made by PARZ1WAL` remains, in the existing `#AAAAAA`/`#FF55FF` colouring. |
| 4 | **Glint** | Re-authored: much larger bright coverage (mean luminance 21.1 → 49.7, >60 luma 12.8 % → 30.5 %). Separate, denser texture for the **armour** glint so it reads on worn armour. |
| 5 | **Obsidian** | Vanilla structure kept, luminance mapped onto 5 colours = dark violet base ×2 + three clearly distinct ice-blue steps. |
| 6 | **Mace** | Median-filtered and re-stepped on a fixed 6-step cold-iron ramp; silhouette untouched. |
| 7 | **Golden apple / enchanted** | Normal one still only sharpened. Enchanted one is now a **separate texture + model override** (Vanilla reuses `golden_apple`): gold body, silver core, 1 px ice-blue rim. |
| 8 | **Respawn anchor** | Re-authored from upload `image-7` — palette measured from it, all 7 faces + the 32-frame animated top (§8.6). |
| 9 | **Glowstone** | Brand-new authored ice-blue glowstone, 4 luminous steps, no orange at all. |
| 10 | **Netherite set** | All **16** netherite models re-stepped on one dark cold-metal ramp (previously only 5 tools were touched). |
| 11 | **Elytra** | Item, broken item **and** the 1.21.11 entity wing texture (`entity/equipment/wings/elytra.png`) on a white/light-silver/ice ramp. |
| 12 | **Wind charge** | Median-filtered, re-stepped on a 5-step ice ramp. |
| 13 | **Ender pearl** | Design kept, brightness +12 % — nothing else. |
| 14 | **Totem** | **Untouched**, still exactly 8 changed pixels. |
| 15 | **Inventory logo** | A7YZ glyphs cut apart and re-assembled with +8 source px letter spacing (68×21 → 72×21, recentred to `(98,59)`). |
| 16 | **Dirt / grass** | Dirt authored (mostly uniform brown, 4 close steps). Grass top + side + side overlay authored as one matching fringe. |
| 17 | **Deepslate** | Authored: finer, cleaner 3-step shading, same darkness as before. |
| 18 | **Stone** | Authored: near-uniform grey, 3 subtle steps, no isolated pixels. |
| 19 | **Preserved** | GUI layout/colours, Totem, End Crystal, pack.png, blue fire, shield, sky, particles — all byte-identical to v3. |

---

## 2. Completion status

### 2.1 Fully implemented in the resource pack

Inventory GUI (icy-blue, Vanilla layout, A7YZ with wider letter spacing at
`(98,59)`) · Totem of Undying (4 blue eye pixels) · **Blue Low Fire** ·
**Low Shield** · Small Totem Pop · custom ice-blue glint (items **and** armour) ·
icy End Crystal entity · authored stone/deepslate/dirt/grass/glowstone ·
obsidian with three ice-blue steps · full-length Vanilla swords and tools,
**complete netherite set (16 files)**, mace, trident, golden + enchanted golden
apple, icy XP bottle, ender pearl, wind charge, **elytra (item + entity wing)** ·
**custom respawn anchor (7 faces)** · toned hit/crit particles · reduced explosion
particles · uploaded title artwork · description `Made by PARZ1WAL`.

### 2.2 Needs OptiFine (or an equivalent)

**Full custom sky.** Sky colour is chosen by dimension/biome in code — not a
texture. Assets are shipped (§7); the pack is fully functional without OptiFine.

### 2.3 Needs a client-side mod

**Complete removal of block-breaking particles** (§5) and **crystal-only**
explosion particle culling (§6). Neither is achievable in a resource pack; §5
contains a concrete Fabric implementation plan.

---

## 3. Blue Low Fire

### 3.1 One texture drives both cases

The `fire` block model (ground fire) and the first-person burning overlay both
sample `textures/block/fire_0.png` and `fire_1.png`. **Re-authoring those two
files changes ground fire and the screen overlay together** — no second asset and
no mod is involved. That is why the same blue design appears in both places.

### 3.2 Why the vanilla flame could not simply be recoloured

Two findings from the actual 1.21.11 assets drove the design:

1. **Alpha is binary** (only 0 and 255) and fire renders with alpha cutout, so
   partial transparency does nothing — only the silhouette matters.
2. **The vanilla flame is a solid mass in its lower rows.** Row occupancy in a
   frame runs `3..9 → 5,7,6,9,9,12,14` pixels, then `10..15 → 14,14,14,13,15,14`.
   Cropping the top therefore leaves a nearly full-width **wall of pixels**, not
   flames; compressing it leaves a lumpy mound. Both were prototyped and rejected
   against reference renders.

### 3.3 The shipped design

The flame is **authored, not derived**:

* **Three tapered tongues** with real gaps between them, built from
  `FIRE_TONGUES = [(3.0, 4.4, 1.55), (7.5, 6.0, 1.25), (12.0, 4.0, 1.70)]`
  (centre, height, taper).
* **Height capped at 6 of 16 px — 37.5% of the block.** Small and compact; the
  upper 62.5% of the texture is transparent.
* **Narrow five-tone palette, nothing reaches pure white:**

  | Tone | Hex | Role |
  |---|---|---|
  | body | `#2c709c` | flame tips / edges |
  | mid | `#3a86b2` | body |
  | light | `#4c9ac4` | body highlights |
  | core | `#68b4d8` | pale cyan inner flame |
  | glint | `#96cce8` | one restrained white-blue pixel per tall tongue |

* **Per-column base variation** so the bottom edge is not one flat band.
* **32 frames per file**, animated with smooth sinusoidal tongue heights and
  slight lateral sway (`0.7 px` height, `0.3 px` sway). `fire_1` uses a different
  phase so the two layers never look identical.
* Vanilla animation `.mcmeta` files are carried over unchanged.

Verified: `16×512`, 32 frames each, only rows 10–15 occupied, **0 warm/orange
pixels remain**, `fire_0 ≠ fire_1`.

### 3.4 Deliberately unchanged

The `flame` **particle** (`particle/flame.png`) stays orange: it is shared with
torches, spawners and campfires, so recolouring it would turn every torch blue.
Say the word if you want it blue anyway.

---

## 4. Low Shield — status and values

**What was verified:** the transform JSON is valid, only the first-person contexts
changed, and the `gui` transform is byte-identical to Vanilla.

**What was NOT verified: I could not launch Minecraft in this environment.** There
is no client, no GPU/display and no assets beyond the client files. Per your
instruction I will not claim an in-game test.

**Direction — corroborated, not guessed.** Vanilla blocking first person is
`translation [-15, 5, -11] / [5, 5, -11]`, `scale 1.25`. A published 1.21.9
first-person before/after walkthrough lowers the shield by **decreasing** that Y
translation (`5 → -1.2`, `scale 1.25 → 1.1`) and reports a clearly improved view.
That confirms the sign convention empirically.

**Shipped values** (a bit lower and smaller than that reference, for "low shield"):

```
firstperson_righthand  translation [-14, -1.5, -11]  scale 1.0
firstperson_lefthand   translation [  5, -1.5, -11]  scale 1.0
rotation unchanged at [0, 180, -5]
```

* vertical shift: **6.5/16 ≈ 0.41 blocks downward** vs Vanilla
* linear size: **80%** of Vanilla → roughly **36% less screen area**
* third person, GUI/inventory icon and the shield texture: untouched

If it still reads too high in your own test, decrease Y further
(`-1.5 → -2.5`); if it sits too low, raise it. It is a single number in
`models/item/shield_blocking.json`.

---

## 5. Block-break particles — why a pack cannot do it, and the mod plan

### 5.1 Confirmed impossible in a resource pack

In 1.21.11 **there is no `assets/minecraft/particles/block.json`** (verified: the
file does not exist in the client assets). Block-break particles are generated by
the engine from the **block atlas** of the block being broken, so there is no
particle definition to redirect and no texture to blank — pointing them elsewhere
is not exposed to packs. The pack therefore does **not** claim this feature.

### 5.2 Optional Fabric implementation plan

The cleanest hook is `ParticleEngine.destroy(BlockPos, BlockState)`, which is what
the client calls for the `PARTICLES_DESTROY_BLOCK` level event.

```java
@Mixin(ParticleEngine.class)
public abstract class NoBlockBreakParticlesMixin {

    @Inject(method = "destroy", at = @At("HEAD"), cancellable = true)
    private void j7yx$skipBlockBreak(BlockPos pos, BlockState state, CallbackInfo ci) {
        // config-gated so it can be toggled in-game
        if (J7YXConfig.REMOVE_BLOCK_BREAK_PARTICLES.get()) {
            ci.cancel();          // no TerrainParticle is spawned at all
        }
    }
}
```

* `fabric.mod.json`: `"depends": {"minecraft": ">=1.21.11"}`, plus
  `"mixins": ["j7yx.mixins.json"]` with `"client": ["NoBlockBreakParticlesMixin"]`.
* Method names must be checked against the **official 1.21.11 mappings** for your
  toolchain — `destroy` is correct for recent versions but should be confirmed at
  compile time.
* Scope note: this removes the particles for **every** block break, including
  other players' and your own block placement feedback. If you want them kept for
  other entities, filter on `Minecraft.getInstance().player` proximity instead.
* Alternative without writing a mod: any existing client-side particle-filter mod
  works, as long as it can cancel `ParticleTypes.BLOCK` specifically.

**Not included in the ZIP.** The pack stays light and vanilla-compatible.

---

## 6. Crystal explosion particles

End Crystal, TNT, creepers, beds and respawn anchors all use the **same**
`explosion_0..15.png` sprites, and `EXPLOSION_EMITTER` has no separate texture in
1.21.11 (there is no `explosion_emitter.json`). A pack therefore **cannot** target
crystals alone.

**What the pack does:** `explosion_*.png` alpha is cut to **42%** with a faint cool
cast — visible clutter drops sharply while the explosion itself, its sound, its
knockback, damage and block destruction are untouched. TNT and creeper explosions
are equally reduced (that is the shared-texture trade-off).

**What a mod would need to do:** set a flag around the explosion created in
`EndCrystal#onRemoved` / `EndCrystal#tick`, then suppress
`ParticleTypes.EXPLOSION_EMITTER` / `EXPLOSION` while the flag is set:

```java
@Mixin(EndCrystal.class)
public class CrystalParticleScopeMixin {
    @Inject(method = "onRemoved", at = @At("HEAD"))
    private void j7yx$begin(Entity.RemovalReason reason, CallbackInfo ci) {
        J7YXFlags.inCrystalExplosion = true;
    }
    @Inject(method = "onRemoved", at = @At("TAIL"))
    private void j7yx$end(Entity.RemovalReason reason, CallbackInfo ci) {
        J7YXFlags.inCrystalExplosion = false;
    }
}
```
…combined with a cancel on the explosion-particle spawn when the flag is set.
That is the only way to keep TNT effects while removing crystal particles.

---

## 7. Custom sky

**Vanilla limit:** the sky colour/gradient is not a texture. A resource pack can
only reach `textures/environment/*` (clouds, sun/moon, `end_sky.png`). Vanilla's
daytime sky is already a natural blue with white clouds, so without OptiFine the
pack simply leaves it alone — nothing is faked.

**Shipped as an optional add-on:**

| File | Purpose |
|---|---|
| `textures/environment/j7yx_sky.png` | 1024×512 artwork — canonical asset for FabricSkyBoxes / Nuit configs |
| `optifine/sky/world0/sky1.png` | same artwork where OptiFine expects it |
| `optifine/sky/world0/sky1.properties` | always-visible, no fade (`startFadeIn=-1`, `endFadeOut=-1`, `blend=alpha`) |

The artwork is a restrained gradient (`#4f9fd8` → `#8cc4e8` → `#d3e8f5` at the
horizon) with soft white clouds; no stars, no fantasy effects.

**Requirements**

* **OptiFine** — works out of the box, *Custom Sky* is on by default in recent
  builds. Delete the `optifine/` folder in the pack to disable.
* **FabricSkyBoxes** (Fabric) or **Nuit** (Sodium ecosystem) — point a
  `square-textured` sky definition at
  `minecraft:textures/environment/j7yx_sky.png`. No config file is shipped for
  these because their schemas differ between versions; the artwork is provided so
  the config is a 5-line job.
* **Without either** — Sky box untouched; the pack remains 100% functional.

---

## 8. Phase 4 — element by element

### 8.1 Title screen (upload `image-6`)

`assets/minecraft/textures/gui/title/background/panorama_overlay.png` is a
**byte-identical copy** of the uploaded image (1 344 × 756, verified by SHA-256).
No resampling, no sharpening and no colour work — the brief forbids regenerating
it, and a direct copy is also the highest quality option.

* Pack-native. The opaque overlay replaces the rotating panorama; the game does
  not tint or dim it beyond what it does to Vanilla's own overlay.
* **Requires** *Options → Video Settings → Menu Background Blur = 0 %*, otherwise
  Minecraft blurs the whole background.
* The overlay is stretched to the window: on a non-16:9 window the artwork is
  stretched, exactly like Vanilla's panorama. Unavoidable, pack-native.
* The previous v2/v3 background (an editorialised `image-2` upscale) is gone by
  request. `pack.png` and the ZIP filename are unchanged.

### 8.2 Description

```json
"description": [
  { "text": "Made by ", "color": "#AAAAAA" },
  { "text": "PARZ1WAL", "color": "#FF55FF" }
]
```

The old title/summary lines are deleted. The two-run colouring is the existing
creator-line colouring, carried over unchanged; only the spelling changed from
`PARZ1VAL` to `PARZ1WAL`. No extra decoration.

### 8.3 Glint

`build_glint()` was re-authored: two diagonal families with wider, brighter
cores plus a crossing shimmer. Measured on the shipped 128×128 textures:

| Texture | Mean luma | Pixels > 60 | Pixels > 140 |
|---|---|---|---|
| v3 `enchanted_glint_item` | 21.1 | 12.8 % | 3.3 % |
| v4 `enchanted_glint_item` | **49.7** | **30.5 %** | 12.0 % |
| v4 `enchanted_glint_armor` | **49.5** | **29.4 %** | 13.2 % |

Worn armour in third person samples `textures/misc/enchanted_glint_armor.png`
(1.21.11 keeps a separate armour glint). It uses the same design but a shorter
stripe period (34 instead of 48), so more streaks land on the small armour UVs.
Visibility is raised through coverage and brightness — the geometry (UVs, blend
mode, `blur` flag) is Vanilla's and cannot be changed from a pack.

**Not verified in-game** (no client available). Everything above is measured on
the texture files, not on a rendered avatar.

### 8.4 Obsidian

Vanilla's luminance structure is kept and mapped onto five fixed colours, so the
crystal facets stay where they are and only the *hue* changes:

| Step | Colour | Share |
|---|---|---|
| very dark violet base | `#0c0814` / `#191126` | ~52 % |
| medium ice blue | `#1f445f` | ~28 % |
| clearly brighter light blue | `#4898c4` | ~13 % |
| brightest accent | `#68b0d8` | ~7 % |

Three clearly distinguishable steps on a violet-black base, never a flat
single-colour blue.

### 8.5 Respawn anchor (upload `image-7`)

Upload `image-7` is a 1 344 × 756 sheet with six ~178 px anchor tiles (four side
faces with a growing blue core, a bright top plate, a crack-covered underside).
Those tiles are **soft**: ~8 800 unique colours per tile and a non-integer
upscale factor, so a direct downscale averages the thin veins away (prototyped,
rejected). The palette and layout are therefore taken from the upload and the
textures are **re-authored at true 16×16**:

* Ice ramp measured from the upload: `#093353`, `#295b7e`, `#3a90c4`, `#54b7ec`,
  `#79dff9`, `#9af2fd`. Stone ramp: `#12121a`, `#1e1e2a`, `#2c2c3a`, `#3a3a4a`,
  `#48485a`.
* Base form of the Vanilla anchor kept: 1 px bevel frame, recessed panel, glowing
  core in the upper middle, fractures towards the bottom.
* **One shared index map** for all five charge states — the state is literally
  the same grid with every ice index shifted by +1. Verified: each step is
  brighter or equal in *every* pixel (0 pixels get darker), so the states cannot
  drift apart in hue.
* `side0`–`side4`, `bottom`, `top_off`, plus a **32-frame** animated `top`
  (16 × 512) and the Vanilla `{"animation": {}}` `.mcmeta`.

### 8.6 Glowstone

Newly authored (Vanilla's orange glowstone is simply not shipped). Periodic
value noise at 6 cells → 3×3 median → de-speckle → four fixed steps

`#2e5a7e` · `#4282ac` · `#64b0d4` · `#98d2ee`

Luminous but never white (no pixel above `#98d2ee`), clean patches, no isolated
noise pixels, and it tiles seamlessly (the noise lattice wraps).

### 8.7 Netherite set, mace

All 16 `netherite_*` item models now share one dark cold-metal ramp
(`#141319` → `#7c849c`) applied as: median filter → 6 fixed luminance steps →
de-speckle. The set is cohesive, the silhouettes are untouched, and the tiers stay
recognisable as netherite (dark body, cool highlights only). `mace.png` gets the
same treatment on a slightly brighter ramp.

### 8.8 Elytra

White base with very light silver and a hint of ice blue, four fixed steps
(`#96a8be`, `#beccda`, `#e0eaf4`, `#fafdff`), applied to **all three** elytra
textures: `item/elytra.png`, `item/elytra_broken.png` and the 1.21.11 entity wing
texture `textures/entity/equipment/wings/elytra.png` — the last one is what you
see on the player's back, so the item icon and the worn wing now match.

### 8.9 Golden / enchanted golden apple

* Golden apple: unchanged from v3 (sharpening only) — "minimal changes".
* Enchanted golden apple: Vanilla has **no** separate texture, its model reuses
  `item/golden_apple`. This pack therefore ships both a new
  `textures/item/enchanted_golden_apple.png` and an override of
  `models/item/enchanted_golden_apple.json` that points at it. Result: gold body,
  silver core highlights, a 1 px ice-blue rim — clearly different from the normal
  apple, not overloaded.

### 8.10 Inventory logo

The A7YZ wordmark is still the alpha-matte extraction of the reference lettering
with the same colours, gamma and sharpening. The four glyphs are now cut apart at
the three column minima of the alpha profile and re-assembled with 8 extra source
pixels between them, then downscaled to 72 × 21 (was 68 × 21) and re-centred to
`(98, 59)`. Letter size is effectively unchanged, the gaps are visibly larger.
Layout, colours and the rest of the GUI are untouched.

### 8.11 Dirt, grass block

* **Dirt**: authored, four close browns, mostly one base tone, no single-pixel
  noise. `coarse_dirt.png` keeps the v3 treatment.
* **Grass top**: authored greyscale (`#858585`/`#909090`/`#9c9c9c`). It **must**
  stay greyscale — `grass_block_top` is biome-tinted by the game, so a baked green
  would be multiplied by the biome colour and turn wrong in every other biome.
  The in-game top is therefore a clean, continuous green, derived from a
  near-uniform texture, exactly as asked.
* **Grass side**: authored dirt plus a baked green fringe using Vanilla's own
  per-column fringe depth `[3,2,3,3,4,1,3,2,4,3,4,3,2,3,3,2]`, so the green→brown
  transition is clean and matches the tinted overlay row for row.
* **Side overlay**: identical fringe shape in greyscale, which is what the game
  tints — the two can never misalign.

### 8.12 Stone, deepslate

Both authored from scratch instead of re-quantised Vanilla (which always keeps
some of the noise). Both use the same recipe: periodic value noise → quantile
levels → de-speckle (any pixel whose level differs from all four neighbours is
folded into the majority). Stone: 3 steps around `#787878`, very low contrast.
Deepslate: 3 steps around `#393940`, finer cells, same darkness as before.
The stone-brick / cobblestone / deepslate-brick families keep their v3 treatment;
their palettes were nudged by ≤3 levels so they still sit next to the new bases.

---

## 9. Blocks and materials (cumulative state)

| Material | State |
|---|---|
| Stone / smooth stone | authored, almost uniform grey, 3 near-base levels |
| Cobblestone, stone bricks (+ cracked/mossy/chiseled) | cleaned, 4–5 levels, shapes intact |
| Deepslate / deepslate family | authored base + cleaned family, dark, low noise |
| Dirt / coarse dirt | authored base, cleaner, original brown kept |
| Grass top / side / overlay | authored, matching fringe, greyscale where tinted |
| Glowstone | new, authored ice-blue, 4 luminous steps |
| Respawn anchor | new, authored from upload `image-7`, 7 faces + animated top |
| Obsidian | 5 fixed colours: violet-black base + three ice-blue steps |
| Bedrock | dark grey `38–72` + navy lift on light pixels |
| Glass | transparency untouched, faint icy frame, `mipmap_strategy: mean` kept |
| **Wool** | **completely Vanilla — not in the pack** |
| **Ores** | **untouched — mineral colours preserved** |
| **Water / Lava** | **completely Vanilla** |

---

## 10. Verification performed

Everything below was measured on the built files, not in a game.

| Check | Result |
|---|---|
| ZIP integrity / entry count | ✅ `testzip` clean, **292** entries, 1.47 MiB |
| ZIP vs staged folder | ✅ identical file set **and** identical SHA-256 for every file |
| All PNGs decode | ✅ 274 |
| All JSON / `.mcmeta` parse | ✅ 17 |
| `pack.mcmeta` | ✅ `min_format`/`max_format` `[75,0]`, description text exactly `Made by PARZ1WAL` |
| Animated textures | ✅ `fire_0/1` 16×512 (32 frames), `respawn_anchor_top` 16×512 (32 frames) + `.mcmeta` |
| Anchor state consistency | ✅ side0→4 each strictly brighter-or-equal in every pixel (58/58/58/36 px change) |
| Totem | ✅ still exactly **8** changed pixels |
| End Crystal | ✅ unchanged, held item icon still Vanilla |
| Title screen | ✅ SHA-256 identical to upload `image-6.png` |
| Texture sizes | ✅ all block/item textures 16×16 (spear_in_hand 32×32, as in Vanilla) |
| File diff v3 → v4 | ✅ 0 removed, 29 added, 21 modified |
| **In-game rendering** | ❌ **not tested** — there is no Minecraft client in this environment |

---

## 11. Honest limitation summary

| Feature | Pack | Needs |
|---|---|---|
| Blue Low Fire (ground + overlay) | ✅ | — |
| Low Shield | ✅ values set, direction corroborated | in-game confirmation by you |
| Small Totem Pop | ✅ | in-game confirmation by you |
| Custom glint, incl. worn armour | ✅ brighter + denser | the *exact* on-body look has to be eyeballed in game |
| Respawn anchor, glowstone, blocks, items | ✅ | in-game confirmation by you |
| Title screen = upload `image-6` | ✅ byte-identical | *Menu Background Blur = 0 %*; non-16:9 windows stretch it |
| Grass top colour | ✅ clean green in game | colour comes from the **biome tint**, not from the texture |
| Custom sky | artwork shipped | **OptiFine** or FabricSkyBoxes |
| Block-break particles | ❌ | **client mod** (§5) |
| Crystal-only explosion culling | partial (global reduction) | **client mod** (§6) |
| Totem in item frames unaffected by the smaller `fixed` transform | ❌ | **client mod** |
| Fullbright | not included, as requested | — |

---

## 12. Rebuilding

```bash
python3 build_pack.py        # ~2 s, writes ZIP + previews
```

Tunables: `ANCHORS`, `LOGO_SIZE`/`LOGO_POS`/`LOGO_LETTER_GAP`, `FIRE_TONGUES`/
`FIRE_MAX_HEIGHT`/`FIRE_*` palette, `build_glint(period=…)`, `build_sky_texture()`,
`DESCRIPTION`, `RA_*` (anchor), `*_PALETTE` (nets/mace/elytra/wind charge),
`STONE_AUTHOR`/`DEEPSLATE_AUTHOR`/`DIRT_AUTHOR`/`GLOWSTONE_AUTHOR`/
`OBSIDIAN_AUTHOR`, `TITLE_OVERLAY`, `GRASS_SIDE_DEPTH`.

Regenerate previews: `preview_anchor.png`, `preview_blocks_p4.png`,
`preview_items_p4.png` are written to `/tmp/pack_preview/` by `previews()` and
copied into the repo root.
