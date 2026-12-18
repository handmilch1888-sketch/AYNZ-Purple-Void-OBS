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

---

# v12 — "J7YX 200 Follower Special" (Komplett-Fix)

Build: `build_v12.py` (on top of the shipped v11 ZIP), QA: `qa_v12.py`,
checkpoints `/tmp/cp12/c1_textures … c5_final`.

| # | Point | What changed | File(s) |
|---|---|---|---|
| 1 | Pack title | `description = "J7YX 200 Follower Special\nMade by Parsival"` | `pack.mcmeta` |
| 2 | Cover | supplied image 1:1, only scaled to 512² (no recolour, no new motif) | `pack.png` |
| 3 | Home / title | new purple cloud background, mirror seam hidden in a haze band, J7YX logo in the title slot, menu buttons free | `gui/title/background/panorama_overlay.png`, `gui/title/minecraft.png` |
| 4 | Sky | broken 3×2 atlas **deleted**; vanilla-safe purple `clouds.png`; seamless cubemap moved to `extras/skybox_mod/` for Skyboxify/OptiFine | `textures/environment/clouds.png` |
| 5 | Mace | 3D override + `items/mace.json` removed → vanilla shape, clean lilac sprite | `items/mace.json`, `models/item/mace.json`, `textures/item/mace.png` |
| 6 | Trident | vanilla 3D renderer restored, own 32² upright trident (purple head, silver shaft), 4-frame water-droplet `.mcmeta`, smaller in hand | `textures/item/trident.png(.mcmeta)`, `models/item/trident_in_hand.json` |
| 7 | Elytra | lilac/pink wings, silhouette kept, no blue | `item/elytra.png`, `item/elytra_broken.png`, `entity/equipment/wings/elytra.png` |
| 8 | Golden apple | vanilla texture and vanilla display, OP apple stays custom | `textures/item/golden_apple.png` |
| 9 | Blast Protection | CIT-Resewn template + six red equipment textures (optional, mod-only) | `extras/cit_resewn/` |
| 10 | Shield break | own 420 ms metallic OGG, `sounds.json` merged, volume 1.0 / pitch 1.0 | `sounds/item/shield/break_j7yx.ogg`, `sounds.json` |
| 11 | Particles | 56 uniquely assignable textures made fully transparent | `textures/particle/{critical_hit,sweep_*,explosion_*,gust_*,small_gust_*,big_smoke_*}` |
| 12 | Glint | item glint ×1.30, armour glint ×1.75 (violet, no white clipping) | `misc/enchanted_glint_item.png`, `misc/enchanted_glint_armor.png` |
| 13 | Stone | pure neutral grey, five light tones, 4–5 px strokes, tileable, no noise | `textures/block/stone.png` |
| 14 | FPS | sky atlas (−764 KiB), 3D weapon models and `*_3d.png` removed, lossless PNG re-compression | whole pack |
| 15 | Delivery | `J7YX_200_Special_v12_1.21.11.zip`, 316 entries, 835 707 B | — |

## v12 technical checks (`qa_v12.py`)

* ZIP opens, `testzip` clean, 316 entries, SHA-256 `5c833e365b2a5bf0e0954edede78005507a43d08ce9dde79d5c9a8cb2dd53938`
* every PNG decodes, every JSON and `.mcmeta` parses
* `pack.mcmeta`: `min_format`/`max_format` `[75, 0]`, description = two lines
* `trident.png` = 128 × 32 sheet (4 frames), `trident.png.mcmeta` animation `[0,1,2,3,2,1]`, frametime 3
* shield OGG decodes with libsndfile 1.2.2: 18 522 samples @ 44.1 kHz = 420 ms, peak 0.82
* blue-pixel scan: only `pack.png` (155 of 262 144 px, 0.06 %) — the supplied cover is
  used 1:1 as ordered, everything else is blue-free
* removed: mace + trident model/item overrides, `*_3d.png`, `optifine/` + `mcpatcher/` sky
* `enchanted_glint_entity.png` does **not** exist in 1.21.11 (checked against the
  vanilla asset index) — entity/armour glint uses `enchanted_glint_armor.png`

## v12 limits

* **Nicht im Minecraft-Client getestet.** No client is available here; all checks are file checks.
* Sky *colour* cannot be changed by a plain pack — the dome stays vanilla, only the
  cloud layer is purple. Cubemap needs Skyboxify/OptiFine (`extras/skybox_mod/`).
* Blast-Protection-red needs CIT-Resewn (+ optional "Show me your blast protection"), see `extras/cit_resewn/README.md`.
* A 3D animation of the trident *tips* in the hand would need EMF/ETF; the droplet
  animation is on the 2D item texture only, not faked.
* Transparent particles: crit, sweep, explosion, wind-charge gust, mace-smash gust and
  big smoke no longer show at all — that is the visual side effect of the request.

---

# v13 — Fix & Politur

Build: `build_v13.py` (Basis v12), QA: `qa_v13.py`, Checkpoints `/tmp/cp13/c1 … c6`.
**Datei:** `J7YX_200_Special_v13_1.21.11.zip` · 313 Einträge · 685 566 B ·
SHA-256 `9dd583cd09c53c3a42d7e12b4e455983ccc46b113115d3c07ce6347dbd696273`

| # | Punkt | Umsetzung |
|---|---|---|
| 1 | Home/Titel | `gui/title/minecraft.png`-Override **entfernt** → Vanilla-Wortmarke zurück; `panorama_overlay.png` **byte-identisch zu v12** (SHA-Vergleich in `qa_v13.py`); kein J7YX, kein Fremdtext |
| 2 | Mace | Vanilla-Silhouette, Körper lila (`hue 273°, sat 0.51`), Griff deutlich violett; keine 3D-/Riesenmodelle |
| 3 | Trident | **Vanilla-16×16-Sprite** als Basis, weiße Zacken unverändert, nur der Türkis-Stiel → Lila (32 Pixel); `trident.png.mcmeta` und `trident_in_hand.json` entfernt → Vanilla-Display/Proportionen |
| 4 | Blast Protection | CIT-Paket **vollständig vorbereitet**: 32 Regeln, 20 rote Texturen, fertiges `J7YX_BlastProtection_CIT_1.21.11.zip`; sichtbar **nur mit CIT Resewn** (+ „Show me your blast protection") |
| 5 | Deepslate-Familie | 9 Texturen auf Vanilla-Struktur, neutrales Grau (`sat 0.00`, lum 68–79), entrauscht + 5 Graustufen |
| 6 | Block-Audit | Stone-Familie (`cobblestone`, `stone_bricks`, `cracked_`, `chiseled_`, `smooth_stone`) auf helles Neutralgrau, `bedrock` dunkelgrau, `mossy_*` grau mit Vanilla-Moosgrün; Obsidian, Gras, Erde, Kies, Stein, Glas, Anchor unverändert |
| 7 | Glowstone | Vanilla-Klumpenstruktur (Hue-Remap des Vanilla-Sprites), rosa-lila `hue 313°, sat 0.29, lum 156` — kein Fensterglas-Look |
| 8 | Abschluss | Checkpoints `c1_branding_home … c6_final`, verlustfreie PNG-Optimierung |

## v13 Block-Audit (Vanilla-Vergleich, Messwerte aus `qa_v13.py`)

| Block | vorher (v12) | nachher (v13) |
|---|---|---|
| deepslate, deepslate_top, cobbled/polished/bricks/tiles/chiseled/cracked | lila, sat ≈ 0.41, lum 29–43 | neutral, sat 0.00, lum 68–79 |
| cobblestone, stone_bricks, cracked_/chiseled_stone_bricks, smooth_stone | lila, sat ≈ 0.17, lum 90–101 | neutral, sat 0.00, lum 180–196 |
| bedrock | lila, sat 0.39, lum 43 | neutral, sat 0.00, lum 81 |
| mossy_cobblestone, mossy_stone_bricks | lila statt Moos | grau + Moosgrün (hue 82°) |
| glowstone | 4-Felder-Fensterlook, lum 103 | Vanilla-Klumpen, rosa-lila, lum 156 |
| unverändert | obsidian (lila, freigegeben), stone, dirt/coarse_dirt, gravel, grass, glass, respawn anchor, fire | — |

## v13 Grenzen

* **Nicht im Minecraft-Client getestet.**
* Blast Protection bleibt **ohne CIT Resewn unsichtbar** — Assets liegen bereit, die Mod fehlt clientseitig.
* Trident-Vanilla-Display heißt: keine Wasser-Tropfen-Animation und keine Hand-Skalierung mehr (die waren v12-Zusätze, jetzt auf Wunsch zurückgesetzt).

---

# v14 — Fix & Politur

Build: `build_v14.py` (Basis v13), QA: `qa_v14.py`, Checkpoints `/tmp/cp14/c1_trident … c6_final`.
**Datei:** `J7YX_200_Special_v14_1.21.11.zip` · 314 Einträge · 699 657 B ·
SHA-256 `e704a317f0330c125c0f33aa40dbe8ef258be283c1618b23ce2e4e8a94a8d906`

| # | Punkt | Umsetzung |
|---|---|---|
| 1 | Trident in der Hand | neue `textures/entity/trident.png` (die 3D-Textur, die Vanilla für Hand/Third-Person nutzt): Türkis → **sattes Lila**, metallene Spitzen hell, alle Pixel voll deckend (`0` halbtransparente Pixel). Hotbar-/Inventar-Sprite `item/trident.png` **byte-identisch zu v13** |
| 2 | Mace | nur noch **eine** Lila-Rampe über dem Vanilla-Sprite → das dunkle Dreieck über dem Griff ist weg (min. Luminanz 81 statt nahezu schwarz); Modell/Item-Definition sind ohnehin Vanilla, nichts wird überschrieben |
| 3 | Glint | neues Muster aus dünnen, geschwungenen Lila-Linien; Item-Mittelhelligkeit 47.8 → **68.3**, Maximum 164 → 221; Rüstung 69.0 → **84.4**; 0 blaue Pixel; `.mcmeta` `blur: true` bleiben |
| 4 | Blöcke | `dirt`, `coarse_dirt`, `grass_block_side`, `grass_block_side_overlay` aus Vanilla neu gebaut (periodischer 3×3-Median + 7 Tonstufen) — Vanilla-Farbwelt, weniger Rauschen, weichere Übergänge; Deepslate-/Stein-Familie, Bedrock und Mossy waren schon in v13 so gebaut |
| 5 | Blast Protection | **vollständig entfernt**: `extras/cit_resewn/`, `J7YX_BlastProtection_CIT_1.21.11.zip`, alle CIT-/Overlay-Reste — im ZIP gibt es 0 Dateien mit `cit`, `citresewn`, `blast_protection`, `optifine` oder `mcpatcher` |
| 6 | Abschluss | Checkpoints `c1_trident … c6_final`, verlustfreie PNG-Optimierung |

## v14 Blockstatus (alle 40 Blocktexturen)

| Status | Blöcke |
|---|---|
| **neu geglättet (Vanilla-Basis)** | dirt, coarse_dirt, grass_block_side, grass_block_side_overlay |
| schon geglättet (v13, Vanilla-Basis) | deepslate, deepslate_top, cobbled_deepslate, polished_deepslate, deepslate_bricks, deepslate_tiles, cracked_deepslate_bricks, cracked_deepslate_tiles, chiseled_deepslate, cobblestone, stone_bricks, cracked_stone_bricks, chiseled_stone_bricks, smooth_stone, bedrock, mossy_cobblestone, mossy_stone_bricks |
| unverändert (bewusst) | glowstone (Vorgabe), obsidian (freigegebene Farbe), stone (neutral, flach), grass_block_top (Grasstil), glass, cobweb, respawn_anchor_* (7), fire_0/fire_1 |

## v14 Grenzen

* **Nicht im Minecraft-Client getestet.**
* Die Handdarstellung des Tridents hängt an `textures/entity/trident.png` — die Textur ist jetzt solide lila; Form und Proportionen bleiben Vanilla (kein Modell, keine Display-Transforms im Pack).
* Glint ist eine einzelne Textur pro Kategorie; „Stärke pro Item" (z. B. Schild schwächer) ist mit einem reinen Pack weiterhin nicht möglich.

---

# v15 — Fix & Politur

Build: `build_v15.py` (Basis v14), QA: `qa_v15.py`, Checkpoints `/tmp/cp15/c1_glint … c5_final`.
**Datei:** `J7YX_200_Special_v15_1.21.11.zip` · 315 Einträge · 697 168 B ·
SHA-256 `909f071f5957491b02ba340d5fb2adb38a47b5406d24a4ab8aa20fd250dda988`

| # | Punkt | Umsetzung |
|---|---|---|
| 1 | Glint | heller, weißer, dünnere Linien: Item-Mittel **68.3 → 98.0** (max 221 → **248**), Rüstung **84.4 → 103.9** (max 244), heiße Linien fast weiß (`255,244,252`) auf mittlerem Violett, Linienbreite `w = 0.105`; nur **7,4 %** der Pixel > 200 (dünn), **0 blaue Pixel**, `.mcmeta` `blur: true` |
| 2 | Erde | `dirt.png` wieder aus der **Vanilla-Textur**: 10 Tonstufen-Raster, warmer Braunshift (×1.08/1.00/0.90), jeder Pixel in warmes Braun gezwungen (`g ≤ 0.82·r`, `b ≤ 0.62·r`) → keine grauen/blauen Punkte, keine dunklen Artefakte (Luminanz 71–143), Wrap-Kante ≈ Innenkante (kachelbar) |
| 3 | Erde/Gras-Seiten | `dirt`, `coarse_dirt`, `grass_block_side` (Grünkappe bleibt Vanilla-Grün) und `grass_block_side_overlay` (nur entrauscht, bleibt Graustufen für den Biom-Tint). `dirt_path`, `podzol`, `mycelium` sind im Pack nicht enthalten |
| 4 | Stein | Basis unverändert (helles Clean-Grau), **5 zusätzliche** kurze Strichpartikel im gleichen Stil (Ton 214/198 + Schattenzeile 190) → 24 Pixel geändert, `max |b−r| = 0` (kein Blaustich) |
| 5 | Mace | Kopf **metallisch silbern** (neutrale Rampe 92→222, 64 % der Pixel), Griff **dicker** (2 px, +8 Pixel Fläche) und lilafarben; neues `models/item/mace.json` mit `parent: handheld_mace` und größeren Hand-Transforms (Third Person 1.15, First Person 1.0), Hotbar/GUI unverändert 1.0 |
| 6 | Abschluss | Checkpoints `c1_glint, c2_dirt_grass, c3_stone, c4_mace, c5_final`, verlustfreie PNG-Optimierung |

## v15 Messwerte (`qa_v15.py`)

| Datei | Wert |
|---|---|
| `enchanted_glint_item.png` | mean 68.3 → 98.0, max 248, bright 7,4 %, 0 blaue px |
| `enchanted_glint_armor.png` | mean 84.4 → 103.9, max 244, bright 11,9 %, 0 blaue px |
| `dirt.png` | 0 blaue px, Luminanz 71–143, Wrap 28.3 vs Innen 24.1 |
| `coarse_dirt.png` | 0 blaue px, Luminanz 59–143 |
| `grass_block_side.png` | 0 blaue px, Grünkappe max `g−r` = 64, Seite braun |
| `stone.png` | 24/256 Pixel geändert (5 neue Striche), max `b−r` = 0 |
| `item/mace.png` | 107 sichtbare Pixel, 64 % Silber / 36 % Violett, min. Luminanz 57 |

Unverändert (Hash-Vergleich): `pack.png`, `pack.mcmeta`, Home-Hintergrund, Glowstone, Obsidian, Trident-Sprite **und** `entity/trident.png`, Inventar, Elytra.

## v15 Grenzen

* **Nicht im Minecraft-Client getestet.**
* `enchanted_glint_entity.png` existiert in 1.21.11 nicht; F5/Rüstung nutzt `enchanted_glint_armor.png`.
* Mace-Größe in der Hand kommt ausschließlich aus Display-Transforms (Modell bleibt `handheld_mace`, keine Geometrie-Änderung, keine Sichtblockade).
