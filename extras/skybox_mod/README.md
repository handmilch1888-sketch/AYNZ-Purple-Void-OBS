# Optional: seamless purple sky (needs a skybox mod)

`J7YX_200_Special_v12_1.21.11.zip` ships **no** cubemap: the old 3x2 atlas made the
vanilla dome show hard cube edges, black triangles and a yellow triangle at the sun,
because vanilla cannot map a 6-face atlas correctly.

## Vanilla fallback (what the pack does now)

* `assets/minecraft/textures/environment/clouds.png` = clean purple cloud layer
* no sky textures at all → vanilla dome, vanilla sun and moon stay intact and clean
* sky *colour* cannot be changed by a plain resource pack (it is a biome/shader value)

## If you use a skybox mod

Copy `optifine/` or `mcpatcher/` (identical) into the pack as
`assets/minecraft/optifine/` resp. `assets/minecraft/mcpatcher/`.

Tested mods: **Skyboxify** (Fabric), **OptiFine**, **Nuit** (Fabric, Skyboxify fork).
The atlas is a seamless 3 x 2 cubemap, 384 px per face (1152 x 768), all 8 shared
edges match to 0.0 mean difference — verified by `sky_seam_report()` in `build_v11.py`.

Not tested in a Minecraft client here. Without such a mod these files do nothing.
