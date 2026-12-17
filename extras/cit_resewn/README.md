# Optional: "Blast Protection = rot" (CIT-Resewn)

This folder is **not** part of the resource pack `J7YX_200_Special_v12_1.21.11.zip`.
A plain resource pack cannot read enchantments — the red armour only appears when a
client-side CIT mod matches the item.

## What you need (client side, Fabric 1.21.11)

1. **Fabric Loader + Fabric API**
2. **CIT Resewn** (`citresewn`) — enables MCPatcher/CIT `.properties` files
3. **"Show me your blast protection"** (optional, but recommended) — writes the
   enchantment into the item name/lore so a CIT rule can actually see it.
   Without it the `nbt.display.Lore` / `nbt.display.Name` filters never match,
   because vanilla does not store enchantment text in the item's display tag.

> CIT Resewn releases lag behind Minecraft versions. If there is no 1.21.11 build,
> this feature simply does nothing — the pack stays fully vanilla-safe.

## Install

1. Copy `optional_pack/assets` **into the resource pack ZIP/folder** (merge, do not
   overwrite existing folders) — or copy it as `assets/` into the pack root.
2. Put the six textures from `textures/` next to the properties files, i.e.
   `assets/minecraft/textures/citresewn/cit/` (CIT Resewn) —
   or `assets/minecraft/textures/cit/` (older MCPatcher layout).
3. Select the pack, equip armour with **Blast Protection**, look at F5.

## Files

| file | item |
|---|---|
| `blast_helmet.properties` | helmet (body texture) |
| `blast_chestplate.properties` | chestplate (body texture) |
| `blast_leggings.properties` | leggings (leggings texture) |
| `blast_boots.properties` | boots (body texture) |

`textures/*_red.png` are recolours of the vanilla 1.21.11 equipment textures
(`entity/equipment/humanoid[/leggings]/<material>.png`) — shading kept, hue forced to red.

## Honest limits

* Not tested in a Minecraft client (no client in the build environment).
* Armour rendering moved to `equipment` assets in 1.21; CIT mods that only replace
  the old `models/armor/*_layer_1.png` textures will not show the red skin.
* Every other enchantment keeps the normal texture — only Blast Protection matches.
