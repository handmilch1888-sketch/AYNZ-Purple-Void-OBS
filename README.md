# J7yx 100 Follower Pack

A lightweight, native-resolution Minecraft Java PvP resource pack for **1.21.11**. The installable archive is [`J7yx-100-Follower-Pack.zip`](J7yx-100-Follower-Pack.zip); its root contains `pack.mcmeta`, `pack.png`, and `assets/` as Minecraft expects.

## Install

Copy the ZIP into `.minecraft/resourcepacks`, then enable **J7yx 100 Follower Pack** from **Options → Resource Packs**. Keep it zipped; do not nest it inside an extra directory.

## Included

- Custom 16px weapon and tool art, including 1.21.11 spear and copper equipment assets
- Blue-accented worn armor, ender pearl, arrows, shield, totem and end crystal
- Low-profile fire texture, blue hit/critical particles, white crosshair, HUD accents and a J7yx-branded inventory panel
- Custom title panorama and an optional OptiFine sky
- Vanilla fallbacks for textures outside the pack's deliberate edits; no custom models, shaders, scripts, or heavy animated atlases

Pack metadata targets resource-pack format **75**. OptiFine is only needed for its optional sky feature; all other pack assets are ordinary vanilla Java resources. No artificial FPS gains are claimed.

## Rebuild the pack

The authored PNGs and archive are included in the repository. To regenerate them after editing `tools/build_j7yx_pack.py`, install Pillow from `tools/requirements.txt`, then run:

```sh
python3 -m pip install -r tools/requirements.txt
python3 tools/build_j7yx_pack.py
```

The script writes `J7yx-100-Follower-Pack/` and the installable ZIP at the repository root.
