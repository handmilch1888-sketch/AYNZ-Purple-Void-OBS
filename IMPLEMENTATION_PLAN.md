# J7YX 100 Follower Pack — Implementation Plan & Technical Specification

**Target:** Minecraft Java Edition **1.21.11** (resource pack format `75.0`)
**Deliverable:** `J7YX_100_Follower_Pack_1.21.11.zip` (263 files, ~2.2 MiB)
**Generator:** `build_pack.py` (deterministic, re-runnable)
**Creator credit:** Made by **PARZ1VAL**

> **v3 — update, not a rewrite.** Every v1/v2 asset is preserved unless a specific
> item below says it changed. The inventory GUI, Totem texture, pack icon, ZIP
> filename and main-menu composition are untouched.

---

## 1. What this version changed

| Change | Why |
|---|---|
| **Blue Low Fire** (ground + burning overlay) | v2 only cropped the orange vanilla flame; the brief asks for a custom icy-blue design. Fully re-authored (§3). |
| **Low Shield values** | v2's values were derived but unverified. Realigned to empirically corroborated numbers (§4). |
| **Custom sky assets** | v2 had none. Artwork + OptiFine config added (§7). |
| **Description line lengths** | Shortened to ≤28 chars so nothing wraps (§9). |
| Everything else | Unchanged — verified against the v2 ZIP. |

---

## 2. Completion status

### 2.1 Fully implemented in the resource pack

Inventory GUI (icy-blue, Vanilla layout, A7YZ at `(100,59)`) · Totem of Undying
(4 blue eye pixels) · **Blue Low Fire** · **Low Shield** · Small Totem Pop ·
custom white/icy-blue glint (items + armor) · icy End Crystal entity · cleaned
stone/deepslate/cobblestone/dirt families · obsidian, bedrock, glass, cobweb ·
full-length Vanilla swords and tools, mace, trident, golden apple, icy XP bottle,
ender pearl, wind charge · toned hit/crit particles · reduced explosion particles ·
1920×1080 title background · description with `Made by PARZ1VAL`.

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

## 8. Blocks and materials

| Material | State |
|---|---|
| Stone / smooth stone | almost uniform grey (3 near-base levels) |
| Cobblestone, stone bricks (+ cracked/mossy/chiseled) | cleaned, 4–5 levels, shapes intact |
| Deepslate family (8 blocks) | dark, clean, less noisy |
| Dirt / coarse dirt | cleaner, original brown kept |
| Obsidian | very dark `#09070e`–`#141220`, blue only on the brightest ~4% |
| Bedrock | dark grey `38–72` + navy lift on light pixels |
| Glass | transparency untouched, faint icy frame, `mipmap_strategy: mean` kept |
| **Wool** | **completely Vanilla — not in the pack** |
| **Ores** | **untouched — mineral colours preserved** |
| **Water / Lava** | **completely Vanilla** |

Unchanged from v2 and re-verified this round; no new block replacements added.

---

## 9. Description and branding

```
J7YX 100 FOLLOWER PACK          #8FD6FF bold
Icy-blue Vanilla+ PvP           #C9DAE8
1.21.11  ·  Low Fire / Glint    #9FB6C9 / #7E97AC
Made by PARZ1VAL                #AAAAAA + #FF55FF
```

Lines are kept ≤28 characters so nothing wraps in the pack list. The credit uses
the reference's exact colours (`#AAAAAA` "Made by", `#FF55FF` "PARZ1VAL").

Unchanged: `pack.png`, ZIP filename, main-menu composition, inventory design.

> **Pack name:** Minecraft takes the display name from the **ZIP filename**, which
> the brief requires to stay `J7YX_100_Follower_Pack_1.21.11.zip`. The title line
> above carries the proper name instead.

---

## 10. Verification performed

| Check | Result |
|---|---|
| ZIP integrity / entry count | ✅ no errors, 263 files |
| All PNGs decode | ✅ |
| JSON / `.mcmeta` parse | ✅ |
| Texture size vs Vanilla | ✅ identical, except `panorama_overlay.png` (1×1 → 1920×1080, intentional) |
| Fire colour | ✅ 0 warm/orange pixels, rows 10–15 only, 32 frames, two distinct layers |
| Shield model | ✅ valid JSON, `gui` context identical to Vanilla |
| Totem texture | ✅ still exactly **8** changed pixels |
| Glint | ✅ 0 purple pixels |
| Blocks / items / GUI / pack.png | ✅ byte-identical to v2 |
| **In-game rendering** | ❌ **not tested** — no Minecraft client in this environment |

---

## 11. Honest limitation summary

| Feature | Pack | Needs |
|---|---|---|
| Blue Low Fire (ground + overlay) | ✅ | — |
| Low Shield | ✅ values set, direction corroborated | in-game confirmation by you |
| Small Totem Pop | ✅ | in-game confirmation by you |
| Custom glint | ✅ | — |
| Custom sky | artwork shipped | **OptiFine** or FabricSkyBoxes |
| Block-break particles | ❌ | **client mod** (§5) |
| Crystal-only explosion culling | partial (global reduction) | **client mod** (§6) |
| Totem in item frames unaffected by the smaller `fixed` transform | ❌ | **client mod** |
| Fullbright | not included, as requested | — |

---

## 12. Rebuilding

```bash
python3 build_pack.py
```

Tunables: `ANCHORS`, `LOGO_SIZE`/`LOGO_POS`, `FIRE_TONGUES`/`FIRE_MAX_HEIGHT`/
`FIRE_*` palette, `build_glint(period=…)`, `build_menu_background(target=…)`,
`build_sky_texture(size=…)`, `DESCRIPTION`.
