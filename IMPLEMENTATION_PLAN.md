# J7YX 100 Follower Pack — Implementation Plan & Technical Specification

**Target:** Minecraft Java Edition **1.21.11** (resource pack format `75.0`)
**Deliverable:** `J7YX_100_Follower_Pack_1.21.11.zip` (282 files, ~2.1 MiB)
**Generator:** `build_pack.py` (deterministic, re-runnable)
**Creator credit:** Made by **PARZ1WAL**
**Backups:** `backup/J7YX_100_Follower_Pack_1.21.11_v5.zip` (previous)
and `backup/J7YX_100_Follower_Pack_1.21.11_v4.zip` (also in git history)

> **v6 — reference pass.** §0 lists every file that changed against v5 and what
> was verified untouched. Nothing outside that list was regenerated.

---

## 0. Phase 6 — reference pass (v5 → v6)

Directly on top of v5; only the points below changed. **20 files differ from
v5 — 3 added, 2 removed, 17 changed** (full list in §0.9).

### 0.1 Stone — brighter and calmer
`STONE_AUTHOR = [(143,143,143),(148,148,148),(153,153,153)]`, one octave of a
fine 12-cell lattice. Measured: **mean 147.5**, only three greys, max 153 — light,
even, nowhere near white, still unmistakably Minecraft stone.

### 0.2 Deepslate — all six faces
The real bug behind "only one side looks changed": Vanilla's deepslate model is a
`cube_column` — `deepslate` on the four **sides** and **`deepslate_top`** on the
top and bottom. v5 only authored the side texture, so top and bottom silently
stayed Vanilla. Now both are authored (`build_deepslate_top()` keeps the
concentric ring of the Vanilla top). Side 60.4, top 60.6, stone 147.5 → clearly
darker. All seven deepslate variants (bricks, cracked bricks, tiles, cracked
tiles, polished, cobbled, chiseled) use the re-aligned palettes.

### 0.3 Glint — the same design, a little more present
The stripe design is untouched (`v = 1.10·b1 + 0.95·b2 + 0.46·o1 + 0.29·o2`,
tint `(0.76, 0.90, 1.0)`). Measured against v5:
item mean 49.7 → **53.9**, armour 49.5 → **53.3**, blue/red ratio 0.80 — a
discreet ice-blue cast, no new pattern, no new animation.

### 0.4 Custom sky — J7YX Ice-Blue Space
image-11 is projected onto a **real cube** (gta 6 × 384² faces, perspective
projection from a 2:1 equirectangular panorama), so the sky turns with the camera
like a real sky instead of scrolling like a flat picture. The poles are faded
into empty space so the equirectangular pinch cannot show up as a wedge.

* **Without any mod:** the pack loads and behaves exactly as before. Vanilla has
  no data-driven in-game sky, so nothing changes visually — verified: the pack has
  no invalid file and no dependency.
* **With OptiFine or Skyboxify (Fabric):** the cubemap is displayed.
  Shipped twice — `assets/minecraft/optifine/sky/world0/` and
  `assets/minecraft/mcpatcher/sky/world0/` — with `sky1.properties`
  (`source=./sky1.png`, `blend=alpha`, `rotate=false`).
  The **3 × 2 face layout** (bottom, top, east / south, west, north) is not a
  guess: it was read out of Skyboxify's `SkyPart.java`.

### 0.5 Respawn anchor — rebuilt from reference 5
Reference 5 is a **soft 174 px render** (~8 700 unique colours per 16 px cell),
so a literal pixel copy is physically impossible; the faces are a 16 × 16
transcription of its design: grey frame, near-black navy body, grey arch
moulding, cyan crystal in the arch, and a **connected** blue fracture web on the
lower half (single-pixel strokes, thinned so no 2 × 2 blobs remain).

Charge handling exactly as ordered:

| state | sides | top | bottom |
|---|---|---|---|
| 0 charges | unlit variant of the same face | `respawn_anchor_top_off` | same bottom |
| 1–4 charges | **one identical texture** (byte-identical files) | `respawn_anchor_top` | same bottom |

The underside is one single texture, identical at every charge. The 32-frame
animation is gone with it (see §0.8).

### 0.6 Apples — image 2 and image 3
* **Golden apple** — image-12's soft illustration transcribed to 16 × 16 on its
  own 32 px art grid, stem redrawn by hand, snapped to the apple's nine tones.
* **Enchanted golden apple** — same apple, and the **entire outer rim** replaced
  by an even purple ramp (`#681c88 → #c45cdc`, brighter at the top, deeper at the
  bottom) plus two discreet purple sheens. The stem keeps its brown. **No blue
  crystal** any more — removed as ordered.
* The plain apple and the OP gap are clearly different items.

### 0.7 Glowstone
**Image 6 was not in the upload** (only five of the six announced files arrived),
so the designated reference for a 1:1 replacement is missing. The glowstone was
instead rebuilt from the glowstone visible in **image-14**: a mosaic of blue
panels (4/4/4 and 5/4/4 px, deliberately uneven) with darker seams, four fixed
blues plus one highlight. As soon as image 6 arrives it can be dropped in 1:1.

### 0.8 Anchor animation
The v5 top was a 32-frame strip. The order says charges 1–4 must look **the
same**, so the top is now a static 16 × 16 plate and the `.mcmeta` is gone.
The blue fire is still animated (its 32-frame strip and `.mcmeta` are untouched).

### 0.9 File diff v5 → v6

**Added (3):** `textures/block/deepslate_top.png`,
`mcpatcher/sky/world0/sky1.png`, `mcpatcher/sky/world0/sky1.properties`

**Removed (2):** `textures/block/respawn_anchor_top.png.mcmeta`,
`textures/environment/j7yx_sky.png` (an unused duplicate of the sky image)

**Changed (17):** stone, deepslate, glowstone, the 5 anchor sides, anchor
bottom, anchor top, anchor top_off, both apples, both glint files,
`optifine/sky/world0/sky1.png`, `optifine/sky/world0/sky1.properties`

**Verified untouched (27/27 byte-identical to v5):** dirt, coarse dirt, grass
top/side/overlay, mace, all netherite tools, obsidian, end crystal, ender pearl,
totem, trident, elytra, fire_0/1 + mcmeta, inventory, title screen, pack.png,
wind charge, cobweb, glass, bedrock.

### 0.10 What was tested / what was not

*Tested on the files:* ZIP integrity, 282 entries, ZIP == staged folder,
264 PNGs decode, every JSON/mcmeta parses, `pack.mcmeta` = format 75.0, anchor
charge 1–4 byte-identical, anchor bottom single, both apples 16 × 16 and
different, deepslate_top present, cubemap 1152 × 768 with properties beside it.

*Not tested:* **no Minecraft client here — the pack was never launched in game.**
Anything about how it looks in game, whether OptiFine/Skyboxify accept the sky
on 1.21.11, and whether the anchor reads as intended at block scale is unverified.

---

## 0A. Phase 5 — correction order (v4 → v5)

### 0.1 Rolled back to the previous good version (v3)

Restored **byte-for-byte** from `restore/v3/`, which holds the files extracted
directly out of the v3 ZIP (commit `aa76ea0`). Verified by SHA-256 in §0.6.

| Element | Result |
|---|---|
| **Obsidian** | v3 texture back, 1:1. The v4 five-step recolour is gone. |
| **Inventory / A7YZ wordmark** | v3 `inventory.png` back, 1:1 — normal letter spacing, no extra strokes or gaps, same font, same colours, same `(100, 59)` position. |
| **Netherite sword / axe / pickaxe / shovel / hoe** | v3 textures back, 1:1. |
| **Mace** | v3 texture back, 1:1. |
| **Wind charge** | v3 texture back, 1:1. |
| **Remaining netherite items** (armour, ingot, scrap, horse/nautilus armour, spear, spear_in_hand, smithing template) | The eleven files v4 introduced are **no longer shipped**, so those items are Vanilla again — exactly the pre-v4 state. |

### 0.2 Redesigned: respawn anchor

Rebuilt from scratch as **strictly mirror-symmetric pixel art** instead of the
mirrored-random crack web that read as a face. The left half of every face is
authored by hand and the right half is generated by mirroring it, so symmetry is
guaranteed by construction, not by eye.

* Dark framed panel (obsidian-grey `#12121a`–`#48485a`) with a light outer frame.
* Eight-pixel corner brackets and an **energy window** (window top edge → bright
  core) in the upper middle — the anchor's own motif from the reference.
* Underside: four-fold symmetric frost web (dashes only, no centre spine).
* All five charge states use **one** index map with the ice index shifted by +1
  per charge, so the states can only get brighter — never a hue drift. Verified
  programmatically: every pixel of state *n+1* is brighter or equal to *n*.
* Top: bright concentric plate, **32 frames** (16 × 512) plus the Vanilla
  `{"animation": {}}` `.mcmeta`, kept animated.
* Palette measured from the supplied reference: `#093353`, `#295b7e`, `#3a90c4`,
  `#54b7ec`, `#79dff9`, `#9af2fd`.

### 0.3 Redesigned: glowstone

Nine luminous lumps on a jittered 3 × 3 lattice, evaluated with a **toroidal**
(wrapping) distance so the tile repeats seamlessly. Each lump has concentric
steps → dark crevice, medium body, bright ring, tight highlight. Four fixed
colours only:

`#2e5a7e` (deep) · `#4282ac` (main structure, 45 %) · `#64b0d4` (bright, 31 %) ·
`#98d2ee` (highlight, 4 %)

Structured by construction — no random speckle, no noise, not a flat blue area,
and no pixel brighter than `#98d2ee`, so it glows without washing out.

### 0.4 Redesigned: stone, deepslate, dirt

* **Stone**: three near-identical greys (`#7e7e7e`, `#838383`, `#888888`), one
  octave of very low-frequency noise → mean **130.2**, spread 126–136. Light,
  calm, clearly still Minecraft stone, not near-white.
* **Deepslate** (per reference image 3): the same recipe but dark — mean **62.9**,
  three fine steps (`#38383e`, `#3e3e44`, `#44444b`), large even areas, no coarse
  patches, still clearly darker than stone. The deepslate-brick family palettes
  were shifted onto the same centre so the variants still match.
* **Dirt**: calmer three-step brown (`#705038`, `#76563d`, `#7c5c43`), one octave,
  only minimal deviation — still unmistakably dirt.

### 0.5 Enchanted golden apple + the J7YX signature

* Body: the apple's own eight Vanilla tones, stepped (median-filtered) so the
  shading bands are clean and noise-free — gold, bright and warm, plus a silver
  top core on the brightest pixels and three deliberate ice-blue accents on the
  lower-left edge.
* **Outer rendering effect kept, recoloured**: a 1 px aura now sits *just outside*
  the silhouette in **turquoise** (`#3ae2ce` lit → `#10968a` shaded). It frames
  the whole item, is impossible to miss next to the plain apple, and — unlike
  v4's rim — it no longer eats the apple's own dark outline.
* **Signature crystal** (new, exclusive): a five-pixel four-pointed ice crystal
  in the lower-right corner — silver-white tips (`#eef6fd`), ice-blue core
  (`#56c6ee`), light arms (`#a8e2f6`). No letters, no logo, only this item.
* The plain **golden apple is untouched**.

### 0.6 Potions

The pack ships **no potion textures**. `textures/item/experience_bottle.png`
(XP bottle) is a separate v2 feature and is unchanged since v3; it is not a
potion. `gui/sprites/container/slot/potion.png` is the empty brewing-stand slot
background, part of the GUI. Nothing to revert.

### 0.7 Verification of this pass

| Check | Result |
|---|---|
| ZIP integrity | ✅ `testzip` clean, **281** entries, 1.46 MiB |
| ZIP vs staged folder | ✅ identical file set **and** identical SHA-256 per file |
| PNGs decode / JSON+mccmeta parse | ✅ 263 PNGs, all JSON valid |
| Rollbacks | ✅ obsidian, inventory, mace, wind charge, 5 × netherite == v3 byte-for-byte |
| 11 v4-only netherite files | ✅ removed, items are Vanilla again |
| Must stay untouched | ✅ totem, glint (item+armour), fire_0/1, elytra, ender pearl, end crystal, trident, golden apple, title screen, `pack.png` all byte-identical to v4 |
| Anchor symmetry | ✅ every face mirror-symmetric (checked in code) |
| Anchor charge states | ✅ each state exclusively brighter-or-equal, no colour drift |
| Anchor top | ✅ 16 × 512 = 32 frames + `.mcmeta` |
| Glowstone | ✅ exactly 4 fixed colours |
| `pack.mcmeta` | ✅ format `[75,0]`, description `Made by PARZ1WAL` |
| **In-game rendering** | ❌ **not tested** — no Minecraft client in this environment |

### 0.8 Not done / not possible

* **No in-game test.** Every statement above is measured on the files.
* **The turquoise outer effect.** "A different striking colour" was applied to
  the 1 px outline around the apple, because that is the per-item element that
  distinguishes it. The *enchantment glint* is a single shared texture used by
  every enchanted item, so recolouring it would change all enchantments — say the
  word and I will do it, but it is not per-item.
* **Anchor crack pattern** is now symmetrical by design; a perfectly natural
  crack web and strict symmetry exclude each other, and symmetry was the explicit
  requirement. If you prefer slight asymmetry within the symmetry, the halves are
  authored as data in `RA_SIDE_HALF` / `RA_BOTTOM_HALF` and can be nudged.


---

## 1. What v4 changed (kept unless §0 says otherwise)

Phase 4 (v4) was the "vollständige Überarbeitung" pass. Full detail per element in
§8; this is the summary. **Everything below still applies except obsidian, the
A7YZ wordmark, netherite, mace, wind charge, respawn anchor, glowstone, stone,
deepslate, dirt and the enchanted golden apple — those are superseded by §0.**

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

**Vanilla limit:** the daytime sky is a shader gradient, not a texture. A pure
Vanilla pack cannot replace it; the only pack-side route is the OptiFine /
MCPatcher custom-sky folder, which OptiFine reads natively and which Fabric
clients read through **Skyboxify**. Nothing in this pack *requires* a mod: with a
plain Vanilla client the Vanilla sky is shown and every other feature works.

### 7.1 Files shipped

| File | Purpose |
|---|---|
| `optifine/sky/world0/sky1.png` | **1152 × 768** ruby-cube layout (3 × 2 tiles, 384 px faces) |
| `optifine/sky/world0/sky1.properties` | `source=./sky1.png`, `blend=alpha`, `rotate=false`, no fade → always on |
| `mcpatcher/sky/world0/sky1.png` | byte-identical copy on the classic MCPatcher path |
| `mcpatcher/sky/world0/sky1.properties` | byte-identical copy |

Tile order in `sky1.png` (the layout OptiFine and Skyboxify both expect):

```
bottom  top     east
south   west    north
```

### 7.2 Why v7 rebuilt the cube map

v6 sampled a panorama once per face and then **faded each face towards black at
its poles**. Baking the fade per face means neighbouring faces no longer agree
on the shared border, which is exactly what showed up in game: large black wedges
around the zenith, a dark band at the horizon and visible edges between faces.

v7 removes that approach completely and builds the cube from the direction vector
of every output pixel instead:

1. **Base sky** — a deep-navy vertical gradient plus ~1 400 deterministic stars
   (equirect-compensated so they stay round near the poles). The artwork is then
   **screened** on top of it, so the reference's black background can no longer
   produce a black hole: it just falls back to the star base.
2. **De-pinching** — an equirect panorama collapses at the poles (every azimuth
   maps to one row), which smears the artwork into a radial wedge. The top and
   bottom 16 % of rows are blended into their own zonal mean colour, which keeps
   the local brightness and therefore the border continuity.
3. **Pole caps** — inside |y| > ~0.55 a star field painted directly in face space
   takes over. The blend weight depends **only on the view direction**, so all six
   faces agree exactly on every shared border.
4. **Cubic projection** — each texel is turned into a direction vector, converted
   to azimuth/elevation and sampled bilinearly from the panorama.

Result (`sky1.png`, measured): **no pixel below 19/255**, 0 pixels darker than
10/255, mean luminance 36–68 per face, and the maximum mean border mismatch
between any two neighbouring faces is **2.45/255** — i.e. below one 8-bit step,
so no seam is resolvable.

### 7.3 Which client features are needed

| Client | Behaviour |
|---|---|
| Vanilla 1.21.11 | Vanilla sky; pack fully functional |
| OptiFine | Cube map used directly — no configuration needed |
| Fabric + Skyboxify | Reads the same `optifine/sky/<dim>/*.properties`, works unmodified |
| Fabric + FabricSkyBoxes | Not shipped (its schema differs per version and is undocumented here); the cube map is still in the pack, so a definition file can be added by hand |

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
| Custom sky | ✅ seamless cube map shipped | **OptiFine** or Fabric + **Skyboxify** (Vanilla falls back to its own sky) |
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

---

## 13. Phase 7 — the v7 pass

Phase 7 was a **targeted** pass on the existing v6 build: six subjects were
reworked, everything else had to stay byte-identical. It is verified that it did —
see 13.4.

### 13.1 What changed, subject by subject

| # | Subject | v6 | v7 |
|---|---|---|---|
| 1 | **Golden apple** | gold body, but a dark rim that read black-ish in the hotbar, soft/noisy shading, stem drawn as a 1 px stick | silhouette re-transcribed from the reference (16 × 16 mask derived from the 40-cell art grid), round body lit from the upper left, tight white core, even amber rim, **no purple at all**, 2 px brown stem in the reference's upper-right tilt |
| 2 | **Enchanted golden apple** | rim derived by edge detection → broken corners, black where purple belonged, cyan "signature crystal" and turquoise halo | same body as #1 with a **closed 1 px purple rim** (bright violet → deep violet, never black), **brown stem**, no blue, no crystal, no metallic sheen; own item model override kept |
| 3 | **Custom sky** | per-face polar fade → black wedges, dark horizon band, visible face edges | rebuilt from scratch in direction space (see §7.2): no pixel below 19/255, borders agree within 2.45/255 |
| 4 | **Stone** | recoloured Vanilla-ish field, lighter blobs up to 5–6 px | near-uniform slab: base 147 with isolated ±3 steps (52 of 256 pixels), no blob larger than a single step, no white |
| 5 | **Glowstone** | v6 stopgap (four-step blue lattice) | literal transcription of the new reference: 7-blue palette, 256 sampled cells |
| 6 | **Glint** | 53.9 (item) / 53.3 (armour) mean | 59.5 / 59.0 — same design, ~10 % brighter only |

### 13.2 Rebuilt vs. kept

**Rebuilt from scratch:** sky cube map (`sky1.png` on both paths), both apple
textures, stone texture, glowstone texture.

**Kept untouched (byte-identical to v6):** respawn anchor (7 faces), deepslate +
`deepslate_top` and the whole deepslate family, dirt, coarse dirt, grass block,
mace, netherite tools/armour, obsidian, End Crystal, ender pearls, totem, trident,
elytra, Low Fire, Low Shield, title screen, `pack.png`, GUI, wind charge, cobweb,
glass, bedrock, `pack.mcmeta`.

### 13.3 File-level diff v6 → v7

282 files before, 282 after: **0 added, 0 removed, 8 modified**.

```
assets/minecraft/mcpatcher/sky/world0/sky1.png
assets/minecraft/optifine/sky/world0/sky1.png
assets/minecraft/textures/block/glowstone.png
assets/minecraft/textures/block/stone.png
assets/minecraft/textures/item/enchanted_golden_apple.png
assets/minecraft/textures/item/golden_apple.png
assets/minecraft/textures/misc/enchanted_glint_armor.png
assets/minecraft/textures/misc/enchanted_glint_item.png
```

### 13.4 QC list — 19 points

| # | Check | Result |
|---|---|---|
| 1 | ZIP opens, 282 entries, no `__MACOSX`, no stray folders | ✅ |
| 2 | `pack.mcmeta` `min_format`/`max_format` = `[75, 0]` (1.21.11) | ✅ |
| 3 | `pack.png` unchanged, 512 × 512 | ✅ |
| 4 | All block/item textures 16 × 16 | ✅ (spear_in_hand 32 × 32, as in Vanilla) |
| 5 | Golden apple: no purple pixel anywhere | ✅ (palette is 6 golds + 3 browns) |
| 6 | Golden apple: silhouette matches the reference mask | ✅ (16 × 16 mask derived from the 40-cell grid) |
| 7 | Enchanted apple: rim closed on all four sides | ✅ (every boundary pixel, 360°) |
| 8 | Enchanted apple: no black, no blue, no metallic pixel in the rim | ✅ (5 violet steps, 114–206 red channel) |
| 9 | Enchanted apple: stem brown, not purple | ✅ |
| 10 | Both apples readable at 16 px hotbar size | ✅ (checked at 1× and 10×) |
| 11 | Sky: no black region on any face | ✅ (min 19/255, 0 px < 10) |
| 12 | Sky: all six faces present, correct 3 × 2 order | ✅ |
| 13 | Sky: neighbouring faces agree on shared edges | ✅ (max mean mismatch 2.45/255) |
| 14 | Sky: no polar wedge / no pinched stars | ✅ (de-pinch + face-space pole caps) |
| 15 | Sky: OptiFine and MCPatcher copies byte-identical | ✅ (SHA-256 match) |
| 16 | Stone: near-uniform, no blob, no white | ✅ (3 tones 144/147/150, isolated) |
| 17 | Glowstone: 7 fixed blues, 16 × 16, tileable | ✅ |
| 18 | Respawn anchor: sides 1–4 byte-identical, bottom charge-independent | ✅ (SHA-256 match) |
| 19 | Deepslate: `deepslate` ≠ `deepslate_top`, both present (cube_column) | ✅ (70/256 px differ, both 16 × 16) |

### 13.5 What was actually tested

**File-tested (real, in this environment):** every pixel statistic above, ZIP
integrity, SHA-256 comparisons, PNG dimensions, `pack.mcmeta` parsing, the
preview renders in `preview_sky.png`, `preview_apples.png`,
`preview_blocks_p7.png`.

**Not tested:** anything that needs a Minecraft client — in-hand/inventory
rendering, the sky turning with the camera, OptiFine/Skyboxify actually loading
the cube map. There is no client in this environment, and no in-game result is
claimed here.

---

## 14. Phase 8 — the v8 pass

v8 is a **targeted** pass on v7. Four subjects were reworked and the whole pack was
re-compressed; everything else had to stay byte-identical or pixel-identical.

### 14.1 What changed, subject by subject

| # | Subject | v7 | v8 |
|---|---|---|---|
| 1 | **Golden apple** | 16 × 16, generated from a 40-cell art grid | **32 × 32**, 1:1 transcription of the reference (image-12): 15-tone palette, gold sphere lit from the upper left, brown stem at the reference's tilt, no purple. Now the same detail level as the illustration instead of a re-interpretation. |
| 2 | **Enchanted golden apple** | 16 × 16, same body + rim | **32 × 32**, 1:1 from image-13: same body, closed purple outline, lavender flecks, brown stem. The two designs are **not** mixed; only these two textures are 32 px. |
| 3 | **Sky cube map** | rebuilt in direction space, polar fade, borders within 2.45/255 | rebuilt again: latitude floor `(16,24,44)` → `(10,15,30)`, a smoothstep vertical blur of the top/bottom 14 % of the equirect (24 px box kernel, no polar caps), and **1 500 stars** placed as random 3-D directions and projected onto the correct face texel — so no star can straddle a seam. |
| 4 | **Respawn anchor** | hand-authored art with a flat ring top and sparse cracks | re-sampled from the reference sheet (image-7): four identical lit sides + one unlit, connected crack lattice, cyan crystal in the frame; top rebuilt as a dark inset with nested `B/W/C` rings and cyan corner plaques; static top for charge 1–4, static bottom. |
| 5 | **Inventory GUI** | `A7YZ` at `(98, 59)`, 72 × 21 | **`J7YZ`** at `(100, 59)`, 66 × 21 — the A's slot is emptied on the v3 sheet, a J drawn in the same serif style and ice-blue metal ramp is composited into the same box, and the 7/Y/Z glyphs keep their original pixels. Nothing else in the GUI changes. |
| 6 | **All 282 PNGs** | deflate level 6 | lossless recompression (deflate 9 + best filter), verified pixel-identical per file. **−276.2 KiB.** |

### 14.2 Sky method (why it is seamless)

1. The reference is wrapped horizontally into a 1152 × 768 equirect, latitudes mapped
   from `SKY_ZENITH (16,24,44)` to `SKY_NADIR (10,15,30)` so the horizon never drops
   into black.
2. `_seam_blend()` cross-fades the horizontal wrap point; `_depinch()` blurs the
   top and bottom 14 % with a vertical smoothstep-weighted box kernel, which removes
   the pinched star streaks near the poles **without** introducing a polar cap (a cap
   was tried and produced a four-lobed dark wedge — rejected).
3. `_paint_stars()` draws 1 500 stars as 3-D directions, converts each to face +
   texel and writes it there, skipping texels brighter than 118/255; bright stars get
   a 4-neighbour plus.
4. Result: 6 × 384 px faces, **min 12/255, mean (27.1, 40.8, 66.5)**, every shared
   edge agrees within **0.98/255** (measured in direction space, all 12 edges), 0 pixels below 10.

### 14.3 Apple method

The references were down-sampled to an exact 32 × 32 grid, palette-anchored to a
15-tone ramp (11 golds `(254,245,173)…(109,56,8)` + 4 purples
`(214,150,228)…(107,28,126)`), and committed as literal 32 × 32 art strings in
`build_pack.py`. Gold uses no purple at all; the enchanted one adds the closed
purple outline and lavender flecks. Both are RGBA with a transparent surround.

### 14.4 Logo method (A7YZ → J7YZ)

The reference lettering only contains A, 7, Y and Z. The A slot (`x 0…~66` of the
250 × 77 alpha matte taken from `image-4.png`, crop `(700,270,1002,372)`) is cleared
and a serif **J** is rendered at the matte's cap height, painted with the same
ice-blue ramp (highlight upper-left, dark navy bottom-right) and composited into the
same box; the strip is then resized as a whole, so the 7/Y/Z glyphs keep their exact
pixels, spacing, size and baseline. Target box `(100, 59)`, 66 × 21 — identical to
the old block, so nothing can overlap.

### 14.5 File-level diff v7 → v8

282 files before, 282 after: **0 added, 0 removed, 13 changed pixels**, 189 further
files differ only in PNG compression (pixels verified identical).

```
assets/minecraft/mcpatcher/sky/world0/sky1.png
assets/minecraft/optifine/sky/world0/sky1.png
assets/minecraft/textures/block/respawn_anchor_bottom.png
assets/minecraft/textures/block/respawn_anchor_side0.png
assets/minecraft/textures/block/respawn_anchor_side1.png
assets/minecraft/textures/block/respawn_anchor_side2.png
assets/minecraft/textures/block/respawn_anchor_side3.png
assets/minecraft/textures/block/respawn_anchor_side4.png
assets/minecraft/textures/block/respawn_anchor_top.png
assets/minecraft/textures/block/respawn_anchor_top_off.png
assets/minecraft/textures/gui/container/inventory.png
assets/minecraft/textures/item/enchanted_golden_apple.png
assets/minecraft/textures/item/golden_apple.png
```

### 14.6 Size

| | Bytes | Note |
|---|---|---|
| v7 | 2 291 907 | |
| v8 | **2 135 871** | **−156 036 B (−6.8 %)** |
| — of which | −276.2 KiB | lossless PNG recompression |
| — of which | +122 KB | the two sky files (stars = entropy) |

### 14.7 QC list — v8

| # | Check | Result |
|---|---|---|
| 1 | ZIP opens, 282 entries, no stray folders | ✅ |
| 2 | every PNG in the ZIP decodes | ✅ (282/282) |
| 3 | `pack.mcmeta` `min_format`/`max_format` = `[75, 0]` | ✅ |
| 4 | `pack.png` 512 × 512 | ✅ |
| 5 | both apples are exactly 32 × 32 RGBA | ✅ |
| 6 | no other texture changed size | ✅ |
| 7 | golden apple contains no purple pixel | ✅ |
| 8 | enchanted apple rim closed, stem brown | ✅ |
| 9 | sky 1152 × 768, 6 × 384 px faces, OptiFine + MCPatcher copies identical | ✅ |
| 10 | sky: no pure black, no polar wedge | ✅ (min 12/255) |
| 11 | sky: all 12 edges + 8 corners seamless | ✅ (max mean mismatch 0.98/255, direction-space check) |
| 12 | anchor sides 1–4 identical, top/bottom static | ✅ |
| 13 | inventory reads J7YZ, same box, same baseline | ✅ (preview render) |
| 14 | no other GUI sheet changed | ✅ |
| 15 | every recompressed PNG pixel-identical to v7 | ✅ (189 files) |
| 16 | pack smaller than v7 | ✅ (−156 036 B) |

### 14.8 What was actually tested

**File-tested in this environment:** ZIP integrity, per-PNG decode, byte and pixel
diffs against the v7 archive, `pack.mcmeta`, image dimensions, sky seam statistics,
palette contents, and the preview renders `preview_sky.png`, `preview_apples.png`,
`preview_anchor.png`, `preview_inventory.png`.

**Not tested:** anything requiring a Minecraft client — the sky turning with the
camera, the 32 px apples in the hotbar/in-hand, the anchor in a real world, OptiFine
or Skyboxify actually loading the cube map. No in-game test was possible here and
none is claimed.

---

## 15. Phase 9 — anchor strip + supplied branding

No texture in this phase was drawn: every pixel comes from the two uploaded
images and nothing else in the pack was touched.

### 15.1 Respawn anchor — literal 1:1 slice

`image-7.png` (1344 × 756) contains six tiles of 174 × 174 px at columns
`51 / 264 / 478 / 692 / 905 / 1119`, rows `291…464`. Each tile is cropped with a
**3 px inset** (that removes the anti-aliased sheet background) and box-averaged
to 16 × 16 — a pure area average, so every output texel is the mean of the
reference pixels it covers (no sampling, no sharpening, no invented detail).

| strip position | file |
|---|---|
| 1 | `respawn_anchor_side0.png` |
| 2 | `respawn_anchor_side1.png` |
| 3 | `respawn_anchor_side2.png` |
| 4 | `respawn_anchor_side3.png` (+ `side4` = byte copy, Vanilla needs five side states for charge 0–4) |
| 5 | `respawn_anchor_top.png` (filled top, used for charge 1–4) |
| 6 | `respawn_anchor_bottom.png` |

`respawn_anchor_top_off.png` is **not** in the strip; it keeps the pack's unlit
plate, so no pixels had to be invented for it.

### 15.2 Branding — supplied transparent lettering

`image-19.png` (1728 × 576) already carries an alpha channel, so the white
background simply is not part of the result. The glyphs are cropped to their ink
box (1621 × 468), resampled in premultiplied space to a **21 px cap height**
(73 × 21 — the old block's height, so the scale is identical) and composited into
`gui/container/inventory.png`, bottom-aligned to the old baseline (row 79) and
centred over `x 96…168`, which clears the player box on the left and the panel
border at `x 173` on the right.

### 15.3 File-level diff v8 → v9

```
assets/minecraft/textures/block/respawn_anchor_bottom.png
assets/minecraft/textures/block/respawn_anchor_side0.png
assets/minecraft/textures/block/respawn_anchor_side1.png
assets/minecraft/textures/block/respawn_anchor_side2.png
assets/minecraft/textures/block/respawn_anchor_side3.png
assets/minecraft/textures/block/respawn_anchor_side4.png
assets/minecraft/textures/block/respawn_anchor_top.png
assets/minecraft/textures/gui/container/inventory.png
```
(`respawn_anchor_top_off.png` unchanged.)

### 15.4 QC

| # | Check | Result |
|---|---|---|
| 1 | eight anchor files, all 16 × 16 | ✅ |
| 2 | tiles come from the strip (no drawn pixels) | ✅ (box average of the inset crops) |
| 3 | side4 identical to side3 | ✅ (byte-identical) |
| 4 | top/bottom static | ✅ (no `.mcmeta`) |
| 5 | lettering has no white background | ✅ (alpha taken as delivered, ink box only) |
| 6 | same cap height and baseline as the old block | ✅ (21 px, rows 59–79) |
| 7 | no overlap with GUI elements | ✅ (x 96…168, border at 173) |
| 8 | every other texture untouched | ✅ (byte-identical to v8) |
| 9 | ZIP integrity + every PNG decodes | ✅ |

**Known limitation, honestly:** the reference tiles are a 3D render, so their
borders do not wrap (left vs. right column differ by ~23/255 on the sides and
~36/255 on the bottom). A single block looks exactly like the reference; a wall of
anchor blocks shows a seam between neighbours. Fixing that would require editing
pixels, which this phase explicitly rules out.

---

## 16. Phase 10 — J7YX 200 SPECIAL (full purple redesign)

Base: the previous build ZIP (`J7YX_100_Follower_Pack_1.21.11.zip`), unpacked
and redesigned in place by `build_v10.py`. Nothing was rebuilt from scratch and
no file outside the pack was changed.

### 16.1 The colour pass

`purple_core.purple_shift_array` moves every pixel whose hue lies between 150°
and 275° with enough saturation into the violet range (274–290°), keeping
saturation and value. Greens, browns, golds and reds are untouched, which is why
grass, dirt, wood and gold keep their material colour while ice-blue, cyan and
blue-grey all become purple. The pass runs over **every** PNG in the pack,
including the OptiFine/MCPatcher sky, before the explicit redesigns below.

Verified: `qa_v10.py` scans all 289 entries for pixels with hue 165–247° and
saturation > 0.2 → **0 hits**.

### 16.2 Authored textures

| file(s) | how |
|---|---|
| `stone`, `smooth_stone` | periodic (integer-frequency) sinusoid noise → 6-step grey-violet ramp, 7 lavender flecks; tiles exactly |
| `deepslate`, `deepslate_top` | same field, vertical grain, ramp in dark violet, one wrapping vein |
| `obsidian` | near-black ramp + one smooth wrapping vein + a dim echo |
| `glowstone` | four 8 × 8 panels, dark 1 px separators, one bright core per panel |
| stone/deepslate family + `bedrock` | luminance transferred onto the matching ramp (structure preserved) |
| `totem_of_undying` | luminance → purple ramp, 8 eye pixels repainted (lila/lavender/purple) + 4 dim silver sparks |
| `enchanted_golden_apple` | stem pixels re-hued to violet, 2 silver rim sparks |
| `enchanted_glint_item/_armor` | 5 interfering periodic wave fields → snaking ribbons, 32-colour palette |
| `end_crystal` | purple remap + mild facet contrast |
| `inventory.png` | v3 sheet re-mapped onto an 8-step deep-purple ramp, lettering band interpolated away, shimmer, J7YX wordmark |
| `pack.png` | new 512² cover |
| `panorama_overlay.png` | new generated purple-void painting + "Home Sweet Home", 192-colour palette |
| `sweep_*.png` | fully transparent (attack swipe removed) |

### 16.3 3D weapons

`models/item/mace.json` — 7 boxes: shaft, two grip bands, head base, head body,
crown, void-core tip; `models/item/trident.json` — 11 boxes: shaft, two bands,
crossbar, three prongs + three tips, socket glow. Both use a single 32 × 32
material atlas and carry their own `display` block for third person, first
person, GUI, ground and item frame. `items/mace.json`, `items/trident.json` and
`items/trident_throwing.json` point every context at these models, so the
vanilla "special" trident renderer is not involved.

### 16.4 QC (file level)

| check | result |
|---|---|
| ZIP `testzip` | clean |
| entries | 289 (282 base + 7 new, 0 removed) |
| PNGs decode | 289 / 289 |
| JSON + mcmeta parse | all |
| model texture references resolve | yes (shield_blocking → vanilla `dark_oak_planks` is intentional) |
| `pack.mcmeta` formats | `[75, 0]` / `[75, 0]` |
| remaining saturated blue/cyan pixels | 0 |
| ZIP size | 1 956 808 B vs 2 291 907 B (v7) |

**Not tested in a Minecraft client** — none available in this environment.
Geometry, transforms and particle behaviour are therefore unverified in-game.

---

## 17. Phase 11 — totem, apples, obsidian, grass, stone, cobweb, sky, trident, glint

Base: the v10 build (`/tmp/base/v10_base.zip`, identical to the committed
`J7YX_200_Special_1.21.11.zip` of commit `52863d7`). Build script `build_v11.py`,
checkpoints written to `/tmp/cp11/c1_textures.zip` and `/tmp/cp11/c2_sky.zip`.

### 17.1 What was touched

| file | change |
|---|---|
| `item/totem_of_undying.png` | vanilla-gold body restored, four eye pixels per eye: white (top-left), pink-lilac (top-right), pink-lilac (bottom-left), dark lila (bottom-right) |
| `item/golden_apple.png` | warmer amber "unconventional" gold + green leaf with a pink-green accent |
| `item/enchanted_golden_apple.png` | same gold + leaf, keeps the purple rim and purple stem |
| `block/obsidian.png` | the drawn purple stripe is gone; the clean void base remains |
| `block/stone.png` | very light, calm grey (5 steps, no speckles) |
| `block/grass_block_top.png` | three calm greens instead of the noisy mix |
| `block/cobweb.png` | clean square web: frame, two diagonals, cross, inner square — white on transparent |
| `optifine|mcpatcher/sky/world0/sky1.png` | new sky: one continuous 3D nebula field, 6 faces, 1152 × 768 |
| `models/item/trident.json` | 1st/3rd-person scale 0.62 (smaller in hand) |
| `models/item/golden_apple.json` (new), `enchanted_golden_apple.json` | 1st/3rd-person scale 0.62, hotbar untouched |
| `misc/enchanted_glint_item.png` / `_armor.png` | item glint mid, armour glint ~45 % stronger |
| `gui/book.png` (new) | fully transparent recipe-book button |
| `sounds.json` (new) | `item.shield.break` re-uses the vanilla cracks at pitch 1.15–1.25 |
| `gui/container/inventory.png` | new supplied J7YX script logo (78 × 25) in the branding slot |
| `gui/title/background/panorama_overlay.png` | supplied nebula, **no custom text** |
| `pack.png` | supplied cover, 512², navy pixels pushed to violet |

### 17.2 Sky seam check (real measurement, not a visual guess)

All six faces are sampled from one 3D fBm field, normalised once for the whole
cube and projected with a consistent right-handed basis. `sky_seam_report()`
compares every pair of edges that point in the same direction:

```
8 edge pairs, worst max difference 0.0, worst mean 0.0 (out of 255)
```

Stars are kept 2 px away from the edges so they cannot create a 1-pixel seam.

### 17.3 Not possible with a plain resource pack (documented, not faked)

* **Blast Protection → red armour.** Vanilla item models cannot look at an
  enchantment. This needs OptiFine/CIT (item NBT/`display.Name` matching),
  CIT-Resewn or a server/mod-side solution. Nothing was invented.
* **Different glint strength per item** (e.g. shield weaker). The pack can only
  ship the item glint and the armour glint; every item shares one file.
* **"Small Totem Pop"** has no separate texture/model in the pack — the totem
  flicker uses `totem_of_undying.png`, so it automatically shares the new eyes.
* **Sky** needs OptiFine or Fabric + Skyboxify; vanilla cannot read
  `optifine/sky` at all.
* **Shield break sound**: no audio encoder in this environment, so the vanilla
  crack sounds are re-used with louder/higher parameters instead of a new OGG.

---

## 18. v12 — Komplett-Fix ("J7YX 200 Follower Special")

`build_v12.py` starts from the shipped v11 ZIP and writes five checkpoints into
`/tmp/cp12` (`c1_textures`, `c2_sky`, `c3_models`, `c4_branding`, `c5_final`).

### 18.1 Decisions that changed v11

* **Sky.** The 3 × 2 atlas was geometrically correct but the *vanilla* renderer can
  never map it, so it produced cube edges, black triangles and a yellow sun triangle.
  It is deleted from the pack; the seamless atlas lives in `extras/skybox_mod/`
  (Skyboxify / OptiFine / Nuit) with its 0.0-seam report preserved. In-pack only
  `textures/environment/clouds.png` remains: periodic value noise (4/8/16 cells),
  alpha ramp 0.42 → 0.82, lavender-white tint — wraps exactly on all four edges.
* **Mace / trident overrides.** `items/mace.json`, `models/item/mace.json`,
  `items/trident.json`, `items/trident_throwing.json`, `models/item/trident.json` and
  the two `*_3d.png` helper textures are deleted so vanilla models/proportions return.
  The trident in-hand size is only touched through
  `models/item/trident_in_hand.json` (display scale 0.72 third person, 0.68 first
  person) — hotbar/GUI size untouched.
* **Trident icon.** Vanilla's own `item/trident.png` is a 32 × 32 upright sprite; the
  new icon follows that layout: 10 px wide head (vanilla ≈ 9), pale tips, pink-lilac
  base accents, silver shaft with highlight column and butt cap. Four frames
  (`frametime 3`, `interpolate true`) carry a droplet down each prong tip.
* **Apple split.** `golden_apple` is vanilla again (texture + display), only
  `enchanted_golden_apple` keeps the custom model — flip one line in `build_models()`
  to make it vanilla as well.
* **Title screen.** `panorama_overlay.png` is built from `art/title_clouds.png`
  (`generate_image`, purple clouds, no galaxy). Its hard lower band is removed by
  mirroring the sky above the seam row and cross-fading a 14 px blurred copy in a
  ±95 px band, which hides the mirror line and adds depth. The J7YX logo
  (`image-28.png`, never redrawn) sits in `gui/title/minecraft.png` at 620 × 256 of
  the 1024 × 256 slot, so it stays clear of the buttons.
* **Glint.** Same source ramp as v11, item ×1.30 +10, armour ×1.75 +18, quantised to
  48 colours (no white clipping bands).
* **Shield break.** First time a real OGG is generated: five inharmonic partials
  (282/659/1183/1867/2711 Hz) + 38 s⁻¹ noise decay, 420 ms, peaks at 0.82, written
  with libsndfile (`SOUNDFILE` VORBIS). `sounds.json` keeps the event map and points
  `item.shield.break` at `item/shield/break_j7yx`, volume 1.0, pitch 1.0.

### 18.2 Particle transparency — side effects (as ordered, documented)

Made fully transparent: `critical_hit`, `sweep_0..7`, `explosion_0..15`,
`gust_0..11` (wind charge), `small_gust_0..6` (mace smash), `big_smoke_0..11`.
Those are the particles' *own* textures, so crit feedback, sweep trails, explosion
puffs, wind-charge gusts, mace smash dust and big smoke become invisible.
Shared textures (`generic_*`, `flash`, `flame`, `lava`, `glitter_*`, `spark_*`,
`effect_*`, `bubble*`, `soul_*`, `sculk_*`, `damage`, `enchanted_hit`, block/item
particles) are untouched — blanking them would also delete block-break, fire, lava
and damage feedback.

### 18.3 Still not possible with a plain pack

* Per-enchantment armour colour (CIT/mod only) — template in `extras/cit_resewn/`.
* Sky colour / skybox without a mod; 3D animated trident tips (EMF/ETF only).
* Shield glint weaker than item glint: both share the same glint texture.

---

## 19. v13 — Fix & Politur

`build_v13.py` baut auf dem v12-ZIP auf, Checkpoints `c1_branding_home`,
`c2_items_mace_trident`, `c3_blastprot`, `c4_blocks_deepslate_audit`,
`c5_glowstone`, `c6_final` in `/tmp/cp13`.

### 19.1 Titelbild
Nur der Override `gui/title/minecraft.png` wird gelöscht, damit die Vanilla-Wortmarke
zurückkommt. `panorama_overlay.png` wird nicht angefasst (Hash-Vergleich v12↔v13 in
`qa_v13.py`). Damit sind Wortmarke, Buttons und „Home"-Bereich wieder rein Vanilla.

### 19.2 Mace & Trident
* Mace: Vanilla-Silhouette (16×16, 99 sichtbare Pixel) bleibt; zwei Rampen — Körper
  `P3→LIL→LIL2→PALE`, Griff `DEEP→P2→P3→LIL` — getrennt über eine Diagonale
  (Grip-Maske von (1,14) nach (8,8)). Kein Blau, keine Cyan-Akzente.
* Trident: **echtes Vanilla-Sprite** (16×16, diagonale Form, weiße Zacken) als Basis.
  Nur Pixel mit `0.30 < hue < 0.62` und `sat > 0.10` (Türkis-Stiel, 32 Pixel) werden
  auf Hue 279° umgefärbt. `.mcmeta` und `trident_in_hand.json` entfallen → keine
  Animation, keine Display-Skalierung, Vanilla-Proportionen.

### 19.3 Blast Protection (CIT)
`build_v13.py::build_cit()` erzeugt 32 `.properties` (4 Slots × 7 Materialien + 4
generische) und 20 rote 64×32-Texturen (Körper + Leggings, je `blast_x.png` und
`blast_x_layer_1/2.png`). Zusätzlich entsteht das installierbare
`J7YX_BlastProtection_CIT_1.21.11.zip`. Rot: `R = 0.42+0.58·L`, `G = 0.04+0.13·L`,
`B = 0.04+0.11·L`. **Ohne CIT Resewn bleibt es unsichtbar** — das ist keine
Pack-Lösung und wird auch nicht als solche gemeldet.

### 19.4 Block-Audit
Messung: mittlere Farbe/Sättigung/Luminanz pro Textur gegen Vanilla
(`hue`-Differenz > 18° **und** `sat` > 0.12 ⇒ „fremd"). Ergebnis: Deepslate-Familie,
Stein-Familie, Bedrock und die beiden Mossy-Blöcke waren lila (sat 0.16–0.42 statt
0.00–0.05). Diese 17 Texturen werden als **Vanilla-Sprite mit Clean-Overlay** neu
gebaut: periodischer 3×3-Median (kachelbar, `np.roll`), Luminanz-Normierung,
Quantisierung auf 5 Graustufen; Mossy behält das Vanilla-Moosgrün. Bewusst
unangetastet: Obsidian (freigegeben), Stein (v12 neutral, lum 204), Erde/Kies/Gras,
Glas, Respawn Anchor, Fire.

### 19.5 Glowstone
Vanilla-Sprite bleibt die Struktur (Klumpen, Ecken, Kanten), nur die gesättigten
Gold-Pixel werden per HSV-Remap auf Hue 313° mit `sat × 0.52`, `val × 1.15` gelegt:
rosa-lila, leuchtend, kachelbar — kein Fensterglas-Look.

---

## 20. v14 — Fix & Politur

`build_v14.py` baut auf v13 auf; Checkpoints `c1_trident`, `c2_mace`, `c3_glint`,
`c4_blocks`, `c5_blast_removed`, `c6_final` in `/tmp/cp14`.

### 20.1 Trident in der Hand
Ursache des „blass-blauen, glasigen" Looks war nicht das Modell, sondern die
**fehlende** `textures/entity/trident.png`: Hand/Third-Person rendert die 3D-Textur,
und die ist Vanilla-türkis. `build_trident_entity()` setzt alle Pixel mit
`sat > 0.06` auf Hue 280° (`sat × 1.30`, `val × 1.04`), helle Metallpixel bekommen
einen Lilastich, und jedes `alpha > 0` wird auf 255 gesetzt (0 halbtransparente
Pixel im Ergebnis). Das Hotbar-Sprite bleibt unangetastet (Hash-Vergleich in
`qa_v14.py`).

### 20.2 Mace
Das „dunkle Dreieck" kam von der v13-Zwei-Rampen-Lösung: die Grip-Maske schnitt in
die Kopfunterseite und färbte sie mit `DEEP (46,22,66)`. v14 nutzt **eine** Rampe
`P3 → LIL → LIL2 → PALE` über die Vanilla-Luminanz (`gamma 0.62`, `×1.45`):
kleinste Luminanz 81, alles violett, Anteil 100 %. Modell/Item-Definition sind
Vanilla (nichts im Pack).

### 20.3 Glint
`glint()` erzeugt zwei überlagerte Sinusfelder mit Phasen-Warping; die Linien sind
Gauß-Ridges (`exp(-(s/w)²)`, `w = 0.17`), also dünn und klar statt breiter Flächen.
Messwerte: Item mean 47.8 → 68.3, max 164 → 221, 8 % Pixel > 180 (dünne Linien);
Rüstung mean 69.0 → 84.4, max 218 → 230. Keine blauen Pixel, kein Clipping bei 255.

### 20.4 Blöcke
`clean_block()` nimmt das Vanilla-Sprite, glättet jeden Kanal mit einem periodischen
3×3-Median (kachelbar via `np.roll`) und quantisiert auf 7 Stufen — Farbe bleibt,
Rauschen geht. v14: dirt, coarse_dirt, grass_block_side, grass_block_side_overlay.
Bewusst unangetastet: glowstone, obsidian, stone, grass_block_top, glass, cobweb,
respawn anchor, fire.

### 20.5 Blast Protection entfernt
`remove_blast_protection()` löscht `extras/cit_resewn/` und
`J7YX_BlastProtection_CIT_1.21.11.zip` und prüft das Staging-Verzeichnis auf
`cit`, `citresewn`, `blast_protection`, `optifine`, `mcpatcher` (0 Treffer). Keine
Mod-Abhängigkeit mehr, keine roten Rüstungstexturen, keine Regeln.

---

## 21. v15 — Glint, Erde/Gras, Stein, Mace

`build_v15.py` baut auf v14 auf; Checkpoints `c1_glint`, `c2_dirt_grass`, `c3_stone`,
`c4_mace`, `c5_final` in `/tmp/cp15`.

### 21.1 Glint
Gleiche Wellen-Konstruktion wie v14 (zwei phasen-gewarp­te Sinusfelder, Gauß-Ridges),
aber: Linienbreite `w` 0.17 → **0.105**, Hot-Farbe `(236,208,252)` → **`(255,244,252)`**,
Basis von `(40,20,58)` auf `(86,54,112)` angehoben, Gain 1.15 → **1.40** (Rüstung 1.60).
Ergebnis: mean 98.0 / max 248 bei nur 7,4 % Fläche > 200 — also helle, feine Linien
statt breiter Flächen; 0 blaue Pixel.

### 21.2 Erde und Gras-Seite
`warm_clean()` benutzt die **Vanilla-Textur** (kein Neuentwurf), rastet die Luminanz
auf ein 10-Stufen-Raster (`floor 58`, damit keine schwarzen Punkte entstehen), skaliert
die Farbe mit `(1.08, 1.00, 0.90)` und zwingt anschließend jeden Pixel in warmes Braun
(`g ≤ 0.82·r`, `b ≤ 0.62·r`). Bei `grass_block_side` wird die Grünkappe (Hue 0.15–0.45,
Sat > 0.20) aus dem Vanilla-Sprite zurückgesetzt. Die Overlay-Textur bleibt Graustufen
(Sie wird zur Laufzeit mit dem Biom-Grün multipliziert).

### 21.3 Stein
Basis bleibt die v12/v13-Steintextur. `build_stone()` prüft für jeden neuen Strich, ob
alle Zielpixel noch Grundton sind (keine Überschreibung bestehender Partikel), malt
4–5 px lange Linien in 214/198 und darunter die übliche Schattenzeile 190. 5 Striche,
24 Pixel, kein Blaustich.

### 21.4 Mace
Kopf: neutrale Silber-Rampe `(92,94,102) → (222,224,230)` über die Vanilla-Luminanz
(`gamma 0.75`). Griff: Diagonale (0.6,14.6) → (7.6,7.6) als Maske, um 1 px nach
unten/rechts verdickt (nur in transparente Flächen), Rampe `(74,38,106) → (184,128,220)`
mit `gamma 0.70`. `models/item/mace.json` erbt `minecraft:item/handheld_mace` und
skaliert nur die Hand-Darstellung (Third Person 1.15, First Person 1.0, GUI 1.0) —
Geometrie bleibt Vanilla.
