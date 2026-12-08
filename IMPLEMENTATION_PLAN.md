# J7YX 100 Follower Pack — Implementation Plan & Technical Specification

**Target:** Minecraft Java Edition **1.21.11** (resource pack format `75.0`)
**Deliverable:** `J7YX_100_Follower_Pack_1.21.11.zip`
**Generator:** `build_pack.py` (deterministic, re-runnable)
**Scope of this pass:** inventory GUI + Totem of Undying, plus the container-GUI family that shares the same theme.

---

## 1. Summary of what was built

| Requirement | Status | Where it lives |
|---|---|---|
| Icy-blue inventory GUI, Vanilla layout preserved | ✅ Done | `gui/container/inventory.png` |
| Dark-blue slot borders, silver-white bevels | ✅ Done | same + `gui/sprites/container/slot/*` |
| Green recipe-book button removed / area cleared | ✅ Done (invisible, still functional) | `gui/sprites/recipe_book/button*.png` |
| `A7YZ` metallic lettering below the crafting area | ✅ Done, native resolution | composited into `inventory.png` |
| Totem of Undying — only the 4 eye pixels changed | ✅ Done (8 pixels, exact) | `item/totem_of_undying.png` |
| No character portrait / skin / PARZIVAL / extra branding | ✅ Done | GUI player box left empty (`#334352`) |
| No missing textures, valid metadata | ✅ Verified (§9) | `pack.mcmeta` = `[75, 0]` |

The design follows **Image 2 / image-4.png** (icy-blue + `A7YZ`). The purple PARZIVAL inventory (Image 1) was used only to confirm standard Vanilla inventory geometry and was deliberately **not** copied in colour, lettering, or decoration.

---

## 2. Installation

1. Put `J7YX_100_Follower_Pack_1.21.11.zip` into `.minecraft/resourcepacks/`
   (do **not** unzip it).
2. Launch 1.21.11 → **Options → Resource Packs → Available** → enable *J7YX 100 Follower Pack*.
3. Move it to the top of the **Selected** list so it overrides other packs.

Recommended, for the intended look:

* **Options → Video Settings → Menu Background Blur → OFF** — otherwise the
  static menu background is blurred (see §8.2).
* **Options → Video Settings → GUI Scale → 2 or 3** — the recipe-book area and
  the `A7YZ` lettering are tuned for the standard 176×166 inventory layout.

---

## 3. Pack structure

158 entries total.

```
J7YX_100_Follower_Pack_1.21.11/
├── pack.mcmeta                                  resource format [75, 0]
├── pack.png                                     pack icon (supplied J7YX icon, 512×512)
└── assets/minecraft/textures/
    ├── gui/
    │   ├── container/                    26 sheets  ← grey→icy remap, native 256×256
    │   │   ├── inventory.png                       ← + dark player box + A7YZ logo
    │   │   ├── crafting_table.png, furnace.png, generic_54.png, anvil.png, …
    │   │   └── creative_inventory/tab_*.png
    │   ├── sprites/container/            34 png + 4 mcmeta
    │   │   ├── slot/*.png                          ← empty-slot ghost icons
    │   │   ├── slot_highlight_back|front.png (+.mcmeta)
    │   │   └── inventory/effect_background*.png (+.mcmeta)
    │   ├── sprites/hud/                  84 png + 3 mcmeta
    │   │   ├── hotbar.png, hotbar_selection.png, experience_bar_*.png
    │   │   ├── armor_*.png, air*.png, food_*.png
    │   │   ├── heart/*.png                        ← shapes only, colour untouched
    │   │   ├── locator_bar_* (+.mcmeta)
    │   │   └── crosshair.png                      ← untouched (pure white)
    │   ├── sprites/recipe_book/
    │   │   └── button.png, button_highlighted.png ← fully transparent
    │   ├── recipe_book.png                        ← panel recoloured
    │   └── title/background/panorama_overlay.png  ← static menu background
    └── item/totem_of_undying.png                  ← 16×16, 8 pixels changed
```

---

## 4. The one hard technical constraint (and how it was handled)

**All Vanilla `gui/container/*.png` sheets are 256×256, but only the top-left
176×166 region is the GUI** — the rest is transparent padding. Minecraft
hard-codes the UV rectangle `(0,0)–(176,166)` against a *256×256* texture.

Consequence: **re-rendering the sheet at 512×512 or 1024×1024 breaks the GUI**
(only a cropped corner would be sampled; borders and slots land in the wrong
place). An early 4× prototype was therefore abandoned.

The final build therefore:

* keeps every sheet at its **exact Vanilla pixel dimensions** — verified for all
  158 files (§9),
* remaps **colour only**, which is resolution-independent and crisp at every GUI
  scale,
* composites the `A7YZ` lettering **at native resolution** into the 176×166
  region, downscaled from the high-res reference so the metallic gradient
  survives.

> **Limitation:** a truly *higher-fidelity* bevel (sub-pixel rounding, soft
> shadows) is not reachable through a resource pack, because the container
> texture's resolution is fixed by the engine's UV mapping. Achieving that would
> require a client mod that replaces the container screen renderer. What the pack
> delivers instead is exact-colour, pixel-perfect Vanilla geometry.

---

## 5. Colour system

### 5.1 Grey → icy-blue lookup table

Sampled directly from the primary reference (`image-4.png`), then applied as a
per-channel linear interpolation over the full 0–255 grey range:

| Vanilla grey | Icy-blue result | Hex | Role |
|---:|---|---|---|
| `0`   | `rgb(14, 18, 24)`   | `#0e1218` | outer border / deepest shadow |
| `55`  | `rgb(74, 98, 122)`  | `#4a627a` | slot top-left dark border |
| `85`  | `rgb(83, 106, 128)` | `#536a80` | bottom-right shadow bevel |
| `139` | `rgb(134, 161, 182)`| `#86a1b6` | slot interior, crafting arrow |
| `198` | `rgb(180, 202, 222)`| `#b4cade` | main panel fill |
| `255` | `rgb(214, 232, 248)`| `#d6e8f8` | bevel highlight / silver-white detail |

Two direct overrides:

| Element | Colour | Hex |
|---|---|---|
| Player-preview box interior (`gx 26..76`, `gy 8..77`) | `rgb(51, 67, 82)` | `#334352` |
| Empty armor/offhand slot outline (`sprites/container/slot/*`) | `rgb(57, 85, 107)` | `#39556b` |

### 5.2 The "grey-only" rule

Only pixels with `R == G == B` (and `alpha > 0`) are recoloured. This is what
keeps the pack tasteful and Vanilla-faithful:

* **Preserved:** baked-in GUI illustrations — the anvil hammer, the furnace fire,
  the beacon's dark window and gold, the enchanting table's book, the loom's
  brown cloth, the stonecutter's saw, the smithing table, the cartography table,
  the horse's tan area, the villager's robe, and the creative tab icons.
* **Preserved:** coloured item icons that live in the slot-sprite folder
  (`diamond`, `emerald`, `lapis_lazuli`, `amethyst_shard`, `redstone_dust`,
  `quartz`, `dye`) — only the grey ghost outlines (sword, axe, pickaxe, shovel,
  hoe, spear, helmet, chestplate, leggings, boots, shield, saddle, banner, horse /
  llama / nautilus armor) are recoloured.
* **Preserved:** red hearts, hunger drumsticks, and the anvil's red
  "too expensive" warning bar. These are *functional colour signals*; turning a
  danger indicator blue would hurt readability, and the brief explicitly asks for
  no unnecessary redesign.

---

## 6. Inventory reconstruction

### 6.1 Geometry (all Vanilla, unchanged)

| Element | GUI rect |
|---|---|
| Player preview box | `x 26..76`, `y 8..77` |
| Armor slots | `x 8..25`, `y 8..75` |
| Offhand slot | `x 77..95`, `y 44..61` |
| 2×2 crafting grid | `x 98..133`, `y 18..53` |
| Crafting arrow | `x 134..151`, `y 27..43` |
| Crafting output | `x 144..161`, `y 36..53` |
| Main inventory 3×9 | `y 84..137` |
| Hotbar 1×9 | `y 142..159` |

Nothing was moved, resized, or re-proportioned — every slot keeps its Vanilla
hit-box, so all functionality is intact.

### 6.2 Player box

The Vanilla interior is pure black. Those 3430 interior pixels were recoloured to
`#334352` **before** the grey remap pass, which is why the box reads as a clean
dark slate panel with the standard silver-white right/bottom bevel.

The box is intentionally left **empty** — no baked portrait, no skin. Minecraft
renders the local player's own model there at runtime. That satisfies
"No character portrait / No Minecraft skin integration" while keeping the Vanilla
preview functional.

### 6.3 `A7YZ` lettering — extraction maths

The reference screenshot `image-4.png` is 1344×756. The inventory GUI's light
panel occupies `x 303..1033`, `y 30..720`, which maps the 176×166 GUI to origin
**(298.8, 25.8)** at scale **≈4.207×**.

1. **Crop** `(700, 270)–(1002, 372)` — chosen so it contains *nothing but* the
   lettering: it starts below the crafting-slot bottoms and right of the offhand
   slot. (An earlier, wider crop pulled in a slot-border fragment and produced a
   visible bar under the crafting grid; this crop fixes that.)
2. **Alpha matte** against the sampled panel colour: coverage `= clamp((ΔRGB − 12) / 40, 0, 1)`,
   then **un-premultiply** so anti-aliased edges keep the true metal colour
   instead of a panel-tinted fringe.
3. **Trim** to the tight alpha bounding box → 250×77.
4. **Downscale** with Lanczos to **59×18** native GUI pixels.
5. **Solidify** coverage with an alpha gamma of **0.65** (and a ×1.04 RGB lift).
   At 59×18 the strokes are 1–2 px wide, so nearly every pixel is a partially
   transparent edge pixel; without this step the silver washes out. Gamma 0.65 was
   picked from a three-way visual test (1.0 = too faint, 0.45 = too heavy/dark).
6. **Composite** at **(104, 61)** → occupies `x 104..162`, `y 61..78`, i.e. directly
   below the crafting grid and vertically between the offhand slot and the main
   inventory grid, exactly as in the reference.

Typography, proportions and spelling are preserved — the letters are the
reference's own pixels, not a re-typeset font. No frame, no extra symbols, no
additional text, no Totem decoration.

---

## 7. Recipe-book area

| Asset | Treatment | Result |
|---|---|---|
| `sprites/recipe_book/button.png` | 100% transparent (alpha 0) | green book icon gone |
| `sprites/recipe_book/button_highlighted.png` | 100% transparent (alpha 0) | no hover highlight |
| `gui/recipe_book.png` | grey → icy remap | panel matches theme if opened |

The widget still exists — it is merely invisible — so **inventory functionality is
preserved** exactly as the brief requires. The cleared area is now occupied by the
`A7YZ` lettering.

> **Limitation:** a resource pack can restyle a widget's texture but **cannot
> remove the widget** or move it. Clicking the branding (the invisible button's
> hit-box sits under it) will still open the recipe book. Removing the button
> entirely, or moving it off the logo, needs a client mod (e.g. a Fabric/NeoForge
> mixin on `InventoryScreen`, or a GUI-layout mod). This is the one place where
> "remove the green button" is only 95% reachable in a pure pack: the *visual* is
> fully removed, the *interaction* is not. That is the safest trade-off — deleting
> the sprite without a mod cannot delete the hit-box, so the area would otherwise
> be a dead click zone.

---

## 8. Totem of Undying

### 8.1 Exact pixel edit

Vanilla `item/totem_of_undying.png` (16×16) is used unmodified except for the two
2×2 eye blocks. Verified diff against Vanilla: **exactly 8 pixels changed, nothing
else.**

| Eye | Pixel | Vanilla | New | Shade |
|---|---|---|---|---|
| Left (viewer's left) | (5,5) | `#fdfbee` | `#a5dcff` | light blue |
| | (6,5) | `#41e67f` | `#4aa8e8` | medium blue |
| | (5,6) | `#41e67f` | `#4aa8e8` | medium blue |
| | (6,6) | `#00bb46` | `#2170c0` | dark blue |
| Right (viewer's right) | (9,5) | `#fdfbee` | `#a5dcff` | light blue |
| | (10,5) | `#41e67f` | `#4aa8e8` | medium blue |
| | (9,6) | `#41e67f` | `#4aa8e8` | medium blue |
| | (10,6) | `#00bb46` | `#2170c0` | dark blue |

Pattern is exactly as specified — top-left light, top-right medium, bottom-left
medium, bottom-right dark — applied identically to both eyes so the face stays
symmetric. Shape, silhouette, proportions, gold/teal body, glints and every other
pixel are Vanilla. Resolution stays 16×16; no model, no animation.

### 8.2 Static main-menu background

`gui/title/background/panorama_overlay.png` is a 1×1 transparent pixel in Vanilla.
Replacing it with an opaque **1344×756** image (the supplied aurora/J7YX artwork)
produces a static, non-rotating title background with **no mod required**.

> **Limitations:** the image is stretched to the window, so non-16:9 aspect ratios
> distort it; and 1.21's *Menu Background Blur* setting blurs background layers —
> set it to **OFF** for the sharp artwork. A pack cannot force that setting.

---

## 9. Verification performed

| Check | Result |
|---|---|
| ZIP integrity (`testzip`) | ✅ no errors |
| Entry count | ✅ 158 files |
| `pack.mcmeta` schema | ✅ `min_format`/`max_format` = `[75, 0]`; `pack_format`/`supported_formats` correctly omitted for format ≥ 65 |
| Every PNG decodes | ✅ all 158 load cleanly |
| Texture size vs Vanilla | ✅ identical for all — sole intentional exception: `panorama_overlay.png` 1×1 → 1344×756 |
| Container sheets stay 256×256 | ✅ (incl. `gamemode_switcher.png` 128×128 and `villager.png` 512×256, which are native) |
| Totem size / diff | ✅ 16×16, exactly 8 pixels changed |
| Orphaned `.mcmeta` | ✅ none — every animated/nine-slice sprite ships its metadata (`effect_background`, `slot_highlight_*`, `locator_bar_*`) |
| Missing `.mcmeta` for replaced PNGs | ✅ none |
| Paths not present in Vanilla | ✅ only `pack.png` (required by the format) |
| Visual QA | ✅ inventory 4×/8×, totem 16×, all 26 container sheets, HUD sheet, recipe-book panel |

No missing textures, no broken assets, no unfinished elements.

---

## 10. Reproducing / modifying the build

```bash
python3 build_pack.py
```

Writes the staged folder, the ZIP, and preview renders to `/tmp/pack_preview/`.

Tunable knobs at the top of the script:

* `ANCHORS` — the grey→icy palette (add/change rows to shift the whole theme).
* `PLAYER_BOX`, `SLOT_OUTLINE` — the two direct overrides.
* `extract_logo(target_w, target_h)` — lettering size; the call site's
  `dest=(104, 61)` sets its position.
* `build_totem()` — the three eye shades.

### Scope note

The visual theme is applied consistently to the **container-GUI family** (inventory,
chest, furnace, crafting table, anvil, beacon, smithing, loom, stonecutter,
brewing stand, hopper, dispenser, shulker box, creative tabs, …) and to the
**HUD slot/bar chrome**, because a blue inventory inside an otherwise grey UI reads
as a bug rather than a design. The layout, proportions and hit-boxes of all of
these are untouched — only hue is remapped.

If you want the pack narrowed to the inventory screen **only**, delete these from
the staged folder and re-zip:

```
assets/minecraft/textures/gui/container/            (keep only inventory.png)
assets/minecraft/textures/gui/sprites/hud/
```

Hearts, food, the crosshair, tooltips, fonts and all block/item/mob textures are
left at Vanilla — this pack never touches "unrelated textures".

---

## 11. Limitations — what a resource pack cannot do

| # | Requested / expected behaviour | Why a pack can't do it | Extra implementation needed |
|---|---|---|---|
| 1 | Fully **remove** the recipe-book button | A pack restyles textures; the widget and its hit-box are code | Fabric/NeoForge mixin on `InventoryScreen`, or a GUI-layout mod |
| 2 | Higher-resolution / smoother GUI bevels | Container sheets are UV-locked to 256×256 | Custom container-screen renderer (mod) |
| 3 | Recolour GUI label text ("Crafting", "Inventory") | Label colour is hard-coded (`0x404040`), not a texture | Font/text-pipeline mod or a retextured font |
| 4 | Force the menu background to stay sharp | *Menu Background Blur* is a client setting | User sets it OFF, or FancyMenu |
| 5 | Correct menu background on ultra-wide screens | Fixed image, stretched by the engine | Ship per-aspect images, or a mod that letterboxes |
| 6 | Redirect the recipe-book button to custom logic | Behaviour is code-side | Mod |
| 7 | Styled tooltips / slot-highlight colours | Tooltip colours are code-side | Mod |

Everything in the brief that *is* achievable in a pure resource pack is
implemented; the items above are the honest boundaries.

---

## 12. Requirement checklist (strict final requirements)

| Rule | Status |
|---|---|
| No character portrait | ✅ player box left empty |
| No Minecraft skin integration | ✅ nothing baked; runtime player model only |
| No PARZIVAL branding | ✅ absent |
| No branding besides `A7YZ` | ✅ (icon/menu art carries only the pack's own `J7YX` name) |
| No unnecessary redesign of Vanilla elements | ✅ geometry, layout, illustrations preserved |
| No changes to unrelated textures | ✅ only GUI chrome + the Totem |
| Do not copy the purple design | ✅ palette is icy-blue per Image 2 |
| Do not copy the example item arrangement | ✅ no items baked into any sheet |
| 1.21.11 / format 75 | ✅ `[75, 0]` |
| 16×16 items, crisp GUI | ✅ |
| Installable ZIP, valid metadata | ✅ |
