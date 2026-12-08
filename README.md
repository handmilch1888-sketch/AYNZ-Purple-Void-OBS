# AYNZ-Purple-Void-OBS

J7YX 100 Follower Pack — Minecraft Java Edition **1.21.11** resource pack.

## Deliverables

| File | Description |
|---|---|
| `J7YX_100_Follower_Pack_1.21.11.zip` | Installable resource pack (drop into `.minecraft/resourcepacks/`, do not unzip) |
| `IMPLEMENTATION_PLAN.md` | Technical specification: colour system, GUI reconstruction, Totem pixel edit, verification, limitations |
| `build_pack.py` | Deterministic generator — rebuilds every asset from the Vanilla 1.21.11 jar assets |

## What's inside

* **Icy-blue inventory GUI** — Vanilla 176×166 layout preserved exactly, grey→icy-blue
  palette remap, dark-blue slot borders, silver-white bevels, dark slate player box.
* **`A7YZ` branding** — metallic silver/icy-blue lettering composited at native
  resolution below the crafting grid (59×18 px at `104, 61`).
* **Cleared recipe-book button** — made fully transparent (still functional), area
  reused for the lettering.
* **Totem of Undying** — Vanilla 16×16 texture with exactly 8 pixels changed:
  light-blue / medium-blue / dark-blue eye gradient.
* Container-GUI family + HUD chrome recoloured with the same palette so the whole
  interface is coherent.

## Build

```bash
python3 build_pack.py
```

Requires `pillow` and `numpy`, plus the extracted 1.21.11 client assets at
`/tmp/vanilla-1.21.11/assets/minecraft`.
