#!/usr/bin/env python3
"""Build the lightweight J7yx 100 Follower Minecraft Java resource pack.

Requires Pillow. All gameplay textures are authored at native 16px scale (or
Minecraft's native UI/entity dimensions); the script is deterministic.
"""
from pathlib import Path
import json, shutil, zipfile
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / 'J7yx-100-Follower-Pack'
# Rebuild from a clean directory so renamed/removed assets never linger in the ZIP.
if PACK.exists():
    shutil.rmtree(PACK)
TEX = PACK / 'assets/minecraft/textures'
NAVY = (18, 31, 54, 255)
DEEP = (11, 20, 37, 255)
BLUE = (92, 174, 220, 255)
ICE = (196, 235, 255, 255)
WHITE = (242, 248, 252, 255)
SILVER = (166, 183, 196, 255)

def save(img, rel):
    p = TEX / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    img.save(p, optimize=True)

def sprite_item(kind, mat):
    """16x16 transparent vanilla-style diagonal silhouette with tiny trim."""
    im = Image.new('RGBA',(16,16),(0,0,0,0)); d=ImageDraw.Draw(im)
    # palettes: dark edge, shaded, main, highlight
    pals={
      'wood':[(83,53,34,255),(130,88,53,255),(174,128,78,255),(211,171,112,255)],
      'copper':[(110,66,42,255),(170,96,57,255),(215,137,84,255),(246,192,131,255)],
      'stone':[(65,75,83,255),(112,124,132,255),(157,168,174,255),(203,213,217,255)],
      'iron':[(91,106,116,255),(145,161,170,255),(196,208,214,255),(235,243,246,255)],
      'gold':[(117,79,20,255),(184,137,30,255),(236,192,52,255),(255,232,115,255)],
      'diamond':[(27,104,111,255),(41,153,160,255),(101,214,218,255),(201,251,250,255)],
      'netherite':[(43,39,49,255),(78,72,83,255),(119,111,119,255),(167,159,163,255)],
    }
    edge,shade,main,hi=pals[mat]
    # handles / hafts
    if kind in ('sword','pickaxe','axe','shovel','hoe','rod'):
      # diagonal grip down-left to upper-right
      for i in range(7):
        x,y=2+i,13-i
        d.point((x,y), fill=edge)
        if x+1<16: d.point((x+1,y), fill=shade)
      d.point((4,11),fill=BLUE); d.point((5,10),fill=ICE)
    if kind=='sword':
      # guard and pommel
      for p in [(6,9),(7,8),(8,9),(9,8),(10,7)]: d.point(p,fill=shade)
      d.point((4,13),fill=main); d.point((3,14),fill=hi)
      # blade, full familiar length
      coords=[(7,7),(8,6),(9,5),(10,4),(11,3),(12,2),(13,1)]
      for i,(x,y) in enumerate(coords):
        d.point((x,y),fill=main if i%3 else hi)
        d.point((x+1,y),fill=shade)
      d.point((14,0),fill=hi)
    elif kind=='pickaxe':
      for x,y,c in [(5,5,edge),(6,4,shade),(7,3,main),(8,2,hi),(9,2,main),(10,3,shade),(11,4,edge),(4,6,shade),(3,7,main),(2,7,hi)]: d.point((x,y),fill=c)
      d.point((11,5),fill=main)
    elif kind=='axe':
      for x,y,c in [(6,5,edge),(7,4,shade),(8,3,main),(9,2,hi),(10,2,main),(11,3,shade),(11,4,edge),(7,6,main),(6,7,shade)]: d.point((x,y),fill=c)
      d.point((8,5),fill=BLUE)
    elif kind=='shovel':
      for x,y,c in [(10,3,edge),(11,2,shade),(12,1,main),(13,1,hi),(13,2,main),(12,3,shade),(11,4,edge)]: d.point((x,y),fill=c)
    elif kind=='hoe':
      for x,y,c in [(10,3,edge),(11,2,shade),(12,2,main),(13,3,shade),(14,3,edge)]: d.point((x,y),fill=c)
    elif kind=='rod':
      for x,y in [(8,1),(9,0),(10,0)]: d.point((x,y),fill=main)
      d.line((10,0,14,4),fill=BLUE,width=1); d.point((14,5),fill=ICE)
    return im

# All six vanilla material sets. Small blue details are isolated to the hilt / head.
materials=['wood','stone','copper','iron','gold','diamond','netherite']
for mat in materials:
  for kind in ['sword','pickaxe','axe','shovel','hoe']:
    # vanilla item identifiers
    name={'wood':'wooden','stone':'stone','copper':'copper','iron':'iron','gold':'golden','diamond':'diamond','netherite':'netherite'}[mat]+'_'+kind
    save(sprite_item(kind,mat),f'item/{name}.png')
# Spears added to modern Java combat: traditional 16px haft, unmistakable narrow point.
for mat_key, material in [('wood','wood'),('stone','stone'),('copper','iron'),('iron','iron'),('gold','gold'),('diamond','diamond'),('netherite','netherite')]:
  im=Image.new('RGBA',(16,16),(0,0,0,0)); d=ImageDraw.Draw(im)
  pal={'wood':(174,128,78,255),'stone':(157,168,174,255),'iron':(196,208,214,255),'copper':(193,124,78,255),'gold':(236,192,52,255),'diamond':(101,214,218,255),'netherite':(119,111,119,255)}[mat_key]
  d.line((3,14,12,3),fill=(75,61,51,255),width=1); d.line((4,14,13,3),fill=(137,104,72,255),width=1)
  d.point((6,10),fill=BLUE); d.point((7,9),fill=ICE)
  d.line((10,5,13,1),fill=pal,width=2); d.point((14,0),fill=WHITE if mat_key in ('iron','diamond','netherite') else pal)
  d.point((11,4),fill=NAVY if mat_key in ('gold','diamond','netherite') else SILVER)
  name={'wood':'wooden','stone':'stone','copper':'copper','iron':'iron','gold':'golden','diamond':'diamond','netherite':'netherite'}[mat_key]
  save(im,f'item/{name}_spear.png')
# Bow: full 16x16 silhouette and three clean pull stages
for stage in range(4):
  im=Image.new('RGBA',(16,16),(0,0,0,0)); d=ImageDraw.Draw(im)
  d.line([(5+stage//2,1),(8,4),(9,7),(8,10),(5+stage//2,14)],fill=(82,55,40,255),width=2)
  d.line([(6,2),(9,5),(10,8),(9,11),(6,13)],fill=(170,128,80,255),width=1)
  d.line([(5+stage//2,1),(5+stage//2,14)],fill=ICE if stage==0 else BLUE,width=1)
  d.line([(5+stage//2,8),(14,8)],fill=SILVER,width=1)
  d.polygon([(14,8),(11,6),(11,10)],fill=BLUE)
  if stage>0: d.point((10-stage,8),fill=ICE)
  save(im, 'item/bow.png' if stage == 0 else f'item/bow_pulling_{stage-1}.png')
# Fishing rods, cast state
for cast in [False,True]:
  im=sprite_item('rod','diamond')
  if cast:
    d=ImageDraw.Draw(im); d.line((10,0,14,4),fill=ICE,width=1); d.line((14,4,14,12),fill=WHITE,width=1); d.point((14,13),fill=BLUE)
  save(im,'item/fishing_rod_cast.png' if cast else 'item/fishing_rod.png')
# Pearl, arrow, shield-held item, and custom totem
im=Image.new('RGBA',(16,16),(0,0,0,0)); d=ImageDraw.Draw(im)
d.ellipse((2,2,13,13),fill=(27,47,74,255),outline=ICE,width=1); d.ellipse((4,3,11,11),fill=(57,145,194,255)); d.point((6,5),fill=WHITE); d.point((9,8),fill=ICE); d.point((5,10),fill=BLUE)
save(im,'item/ender_pearl.png')
im=Image.new('RGBA',(16,16),(0,0,0,0)); d=ImageDraw.Draw(im)
d.line((2,13,12,3),fill=(105,116,124,255),width=1); d.line((3,13,13,3),fill=SILVER,width=1)
d.polygon([(10,2),(14,1),(13,5)],fill=ICE); d.point((2,12),fill=BLUE); d.point((1,14),fill=NAVY)
save(im,'item/arrow.png')
im=Image.new('RGBA',(16,16),(0,0,0,0)); d=ImageDraw.Draw(im)
d.polygon([(4,1),(12,1),(14,3),(14,12),(8,15),(2,12),(2,3)],fill=NAVY,outline=ICE)
d.line((4,4,12,4),fill=BLUE,width=1); d.line((4,6,8,9,12,6),fill=ICE,width=1); d.point((8,7),fill=WHITE)
save(im,'item/shield.png')
# Familiar totem silhouette, creamy white figure, icy eyes and understated halo.
im=Image.new('RGBA',(16,32),(0,0,0,0)); d=ImageDraw.Draw(im)
d.rectangle((4,1,11,4),fill=(205,179,116,255)); d.rectangle((3,4,12,12),fill=(229,222,196,255)); d.rectangle((2,6,3,10),fill=(183,154,96,255)); d.rectangle((12,6,13,10),fill=(183,154,96,255))
d.rectangle((5,6,6,7),fill=BLUE); d.rectangle((9,6,10,7),fill=BLUE); d.point((5,6),fill=ICE); d.point((9,6),fill=ICE)
d.rectangle((7,8,8,9),fill=(140,113,75,255)); d.rectangle((5,12,10,20),fill=(211,202,174,255)); d.rectangle((3,14,5,19),fill=(183,154,96,255)); d.rectangle((10,14,12,19),fill=(183,154,96,255)); d.rectangle((5,20,7,29),fill=(158,137,101,255)); d.rectangle((8,20,10,29),fill=(158,137,101,255)); d.rectangle((4,29,7,30),fill=NAVY); d.rectangle((8,29,11,30),fill=NAVY)
d.line((7,12,8,12),fill=ICE); d.point((7,16),fill=BLUE); d.point((8,17),fill=ICE)
save(im,'item/totem_of_undying.png')
# Crystal item thumbnail echoes the placed entity's twin-prism silhouette.
im=Image.new('RGBA',(16,16),(0,0,0,0)); d=ImageDraw.Draw(im)
d.polygon([(3,13),(6,3),(9,13)],fill=(68,151,197,255),outline=ICE); d.polygon([(6,3),(8,12),(6,13),(3,13)],fill=(149,220,241,255)); d.polygon([(10,13),(12,6),(15,13)],fill=(45,111,160,255),outline=WHITE); d.point((6,5),fill=WHITE); d.point((12,8),fill=ICE)
save(im,'item/end_crystal.png')
# Common item icons which fit the same restrained palette.
for name,col in [('trident',(108,197,214,255)),('spectral_arrow',ICE)]:
  im=Image.new('RGBA',(16,16),(0,0,0,0)); d=ImageDraw.Draw(im)
  d.line((3,13,12,4),fill=col,width=1); d.line((12,4,12,1),fill=WHITE); d.line((12,4,15,4),fill=BLUE); d.point((2,14),fill=NAVY)
  save(im,f'item/{name}.png')
# Shield entity base including elegant blue heraldic chevron; 64x64 native shield canvas.
for fname in ['shield_base.png','shield_base_nopattern.png']:
  im=Image.new('RGBA',(64,64),(0,0,0,0)); d=ImageDraw.Draw(im)
  d.polygon([(8,4),(56,4),(56,39),(48,49),(32,60),(16,49),(8,39)],fill=(18,31,54,150),outline=ICE)
  d.line((12,9,52,9),fill=(43,63,89,255),width=2)
  d.line((14,16,32,29,50,16),fill=BLUE,width=3)
  d.line((19,21,32,31,45,21),fill=ICE,width=1)
  d.polygon([(28,34),(32,30),(36,34),(32,39)],fill=(116,199,230,255))
  d.line((12,40,32,54,52,40),fill=(57,103,145,255),width=1)
  if fname.endswith('nopattern.png'):
    # This texture is used for the unpatterned held shield; keep the design restrained.
    d.line((32,10,32,47),fill=(35,56,82,255),width=1)
  save(im,'entity/'+fname)

# Refined armor layers, preserve the classic layered shape and strong material readability.
def armor_layer(diamond=False, nether=False):
  im=Image.new('RGBA',(64,32),(0,0,0,0)); d=ImageDraw.Draw(im)
  if diamond: base=(34,129,141,255); light=(108,211,215,255); accent=BLUE; dark=(19,79,91,255)
  elif nether: base=(58,53,64,255); light=(123,116,126,255); accent=(39,58,82,255); dark=(30,29,38,255)
  else: base=(155,169,176,255); light=(218,228,232,255); accent=BLUE; dark=(92,107,116,255)
  # torso and shoulders (texture atlas silhouette layout)
  for box in [(20,1,27,11),(28,1,35,11),(16,4,19,12),(36,4,39,12),(20,12,27,22),(28,12,35,22),(4,1,11,11),(12,1,15,11),(40,1,47,11),(48,1,51,11)]:
    d.rectangle(box,fill=base,outline=dark)
    x1,y1,x2,y2=box; d.line((x1+1,y1+1,x2-1,y1+1),fill=light,width=1)
  # seam and signature small accent piping
  d.line((27,3,27,10),fill=accent,width=1); d.line((28,3,28,10),fill=light,width=1)
  d.line((21,14,26,14),fill=light,width=1); d.point((22,16),fill=accent); d.point((33,16),fill=accent)
  return im
save(armor_layer(), 'models/armor/iron_layer_1.png')
save(armor_layer(diamond=True), 'models/armor/diamond_layer_1.png')
save(armor_layer(nether=True), 'models/armor/netherite_layer_1.png')
# Layer 2 legs atlas (same 64x32 arrangement)
for name,base,dark,light,accent in [
 ('iron',(155,169,176,255),(92,107,116,255),(218,228,232,255),BLUE),
 ('copper',(182,112,69,255),(100,61,43,255),(235,171,118,255),BLUE),
 ('diamond',(34,129,141,255),(19,79,91,255),(108,211,215,255),BLUE),
 ('netherite',(58,53,64,255),(30,29,38,255),(123,116,126,255),(39,58,82,255)),
 ('gold',(203,157,43,255),(128,89,21,255),(255,222,104,255),BLUE),
 ('chainmail',(130,145,154,255),(68,82,93,255),(206,217,221,255),BLUE)]:
  im=Image.new('RGBA',(64,32),(0,0,0,0)); d=ImageDraw.Draw(im)
  for box in [(20,1,27,11),(28,1,35,11),(4,1,11,11),(12,1,15,11),(40,1,47,11),(48,1,51,11)]:
    d.rectangle(box,fill=base,outline=dark); x1,y1,x2,y2=box; d.line((x1+1,y1+1,x2-1,y1+1),fill=light)
  for x in range(20,36,2): d.point((x,7),fill=accent)
  save(im,f'models/armor/{name}_layer_2.png')
# Gold and chainmail layer 1
for name,base,dark,light,accent in [('gold',(203,157,43,255),(128,89,21,255),(255,222,104,255),BLUE),('copper',(182,112,69,255),(100,61,43,255),(235,171,118,255),BLUE),('chainmail',(130,145,154,255),(68,82,93,255),(206,217,221,255),BLUE)]:
  im=Image.new('RGBA',(64,32),(0,0,0,0)); d=ImageDraw.Draw(im)
  for box in [(20,1,27,11),(28,1,35,11),(16,4,19,12),(36,4,39,12),(20,12,27,22),(28,12,35,22),(4,1,11,11),(12,1,15,11),(40,1,47,11),(48,1,51,11)]:
    d.rectangle(box,fill=base,outline=dark); x1,y1,x2,y2=box; d.line((x1+1,y1+1,x2-1,y1+1),fill=light)
  d.line((27,3,27,10),fill=accent); d.line((28,3,28,10),fill=light)
  save(im,f'models/armor/{name}_layer_1.png')
# Modern 1.21.11 equipment texture locations (layer 1 = humanoid, layer 2 = leggings).
# Keep the legacy model/armor aliases too for OptiFine and older compatible tooling.
for mat in ['iron','diamond','netherite','gold','copper','chainmail']:
  source1=TEX/'models/armor'/f'{mat}_layer_1.png'
  source2=TEX/'models/armor'/f'{mat}_layer_2.png'
  if source1.exists():
    target=TEX/'entity/equipment/humanoid'/f'{mat}.png'; target.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(source1,target)
  if source2.exists():
    target=TEX/'entity/equipment/humanoid_leggings'/f'{mat}.png'; target.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(source2,target)

# Low fire: the upper flame is transparent, reducing visual obstruction while preserving fire appearance.
for i in range(2):
  im=Image.new('RGBA',(16,32),(0,0,0,0)); d=ImageDraw.Draw(im)
  for y in range(12,32):
    for x in range(16):
      h=(x*3+y*5+i*7)%13
      if y > 31-(h+4):
        c=(255,190,47,220) if h<5 else ((250,108,26,230) if h<10 else (185,55,20,210))
        im.putpixel((x,y),c)
  # Fine transparent feathering at the reduced-height crown.
  save(im,f'block/fire_{i}.png')
# Compact vanilla-style hit / crit / damage sprites.
for name,points in {
 'crit':[(7,1),(4,4),(11,4),(2,7),(13,8),(5,11),(10,13),(7,8)],
 'enchanted_hit':[(7,1),(4,4),(11,4),(2,7),(13,8),(5,11),(10,13),(7,8)],
 'damage_indicator':[(7,2),(4,5),(10,5),(2,8),(13,8),(5,12),(10,12)],
 'sweep':[(2,10),(5,7),(8,5),(12,4),(13,5),(9,7),(6,9),(3,12)]}.items():
  im=Image.new('RGBA',(16,16),(0,0,0,0)); d=ImageDraw.Draw(im)
  col=BLUE if name!='damage_indicator' else ICE
  for j,(x,y) in enumerate(points): im.putpixel((x,y), WHITE if j%3==0 else col)
  save(im,f'particle/{name}.png')
# Subtle accent texture overlays for recognizable ore/block textures.
for name in ['diamond_ore','deepslate_diamond_ore','iron_ore','deepslate_iron_ore','gold_ore','deepslate_gold_ore']:
  im=Image.new('RGBA',(16,16),(0,0,0,0)); d=ImageDraw.Draw(im)
  if 'diamond' in name: c1=(37,125,137,255); c2=(153,230,233,255)
  elif 'iron' in name: c1=(142,158,166,255); c2=(208,226,231,255)
  else: c1=(193,147,40,255); c2=(247,217,116,255)
  pts=[(3,3),(4,3),(3,4),(10,2),(11,3),(9,8),(10,8),(11,9),(4,11),(5,12),(12,13)]
  for j,p in enumerate(pts): d.point(p,fill=c2 if j%3==0 else c1)
  save(im,f'block/{name}.png')
# Obsidian and bedrock variants, restrained navy facets; native 16x16 seamless pixel patterns.
for name in ['obsidian','crying_obsidian']:
  im=Image.new('RGBA',(16,16),(0,0,0,0)); d=ImageDraw.Draw(im)
  colors=[(17,20,37,255),(25,35,59,255),(35,55,85,255),(46,77,112,255),(83,133,171,255)]
  for y in range(16):
    for x in range(16):
      n=(x*13+y*7+(x*y)%11)%19
      if n<10: c=colors[0]
      elif n<14: c=colors[1]
      elif n<17: c=colors[2]
      else: c=colors[3]
      im.putpixel((x,y),c)
  for p in [(2,3),(3,3),(9,6),(10,6),(6,12),(7,12)]: d.point(p,fill=colors[4])
  if name=='crying_obsidian':
    for p in [(4,4),(11,9),(5,13)]: d.point(p,fill=ICE)
  save(im,f'block/{name}.png')
im=Image.new('RGBA',(16,16),(0,0,0,255)); d=ImageDraw.Draw(im)
for y in range(16):
  for x in range(16):
    n=(x*11+y*17+x*y)%19
    c=(14,20,33,255) if n<7 else ((27,40,62,255) if n<13 else ((47,66,91,255) if n<17 else (76,104,132,255)))
    im.putpixel((x,y),c)
save(im,'block/bedrock.png')
# Water layers: alpha retains transparency and avoids a heavy visual change.
for name in ['water_still','water_flow']:
  im=Image.new('RGBA',(16,16),(0,0,0,0)); d=ImageDraw.Draw(im)
  for y in range(16):
    for x in range(16):
      if (x*3+y*5+(x*y)%7)%9<3: im.putpixel((x,y),(90,175,213,70 if name=='water_still' else 90))
  for x in range(0,16,4): d.point((x,(x*3+2)%16),fill=(175,223,243,120))
  save(im,f'block/{name}.png')
im=Image.new('RGBA',(16,16),(0,0,0,0)); d=ImageDraw.Draw(im)
d.rectangle((0,0,15,15),outline=(198,232,247,170)); d.line((2,3,13,3),fill=(255,255,255,100)); save(im,'block/glass.png')
# Clean vanilla-style sun and a 16-phase silver/icy moon sheet (8 columns x 4 rows).
im=Image.new('RGBA',(16,16),(0,0,0,0)); d=ImageDraw.Draw(im)
d.rectangle((6,1,9,14),fill=(242,222,161,255)); d.rectangle((1,6,14,9),fill=(242,222,161,255)); d.rectangle((3,3,12,12),fill=(255,241,197,255)); d.rectangle((5,5,10,10),fill=(252,249,222,255)); d.point((4,4),fill=ICE)
save(im,'environment/sun.png')
moon=Image.new('RGBA',(128,64),(0,0,0,0)); md=ImageDraw.Draw(moon)
for phase in range(32):
  col,row=phase%8,phase//8; cx=col*16+8; cy=row*16+8
  # Moon sprite sheet uses the usual 16x16 cell cadence. Phase mask cycles through crescents.
  md.ellipse((cx-5,cy-5,cx+5,cy+5),fill=(202,224,235,255))
  offset=round((phase%8-3.5)*1.4)
  if phase%16<8: md.ellipse((cx-5+offset,cy-5,cx+5+offset,cy+5),fill=(0,0,0,0))
  else: md.ellipse((cx-5-offset,cy-5,cx+5-offset,cy+5),fill=(0,0,0,0))
  md.point((cx-2,cy-2),fill=(242,249,251,255)); md.point((cx+2,cy+1),fill=(168,201,220,255))
save(moon,'environment/moon_phases.png')
# Crystal entity atlas (recognizable magenta crystal changed to ice/blue faceted shards).
im=Image.new('RGBA',(64,32),(0,0,0,0)); d=ImageDraw.Draw(im)
# cluster of two prisms across the atlas; restrained blue glass facet colors
palette=[(25,71,113,255),(46,126,179,255),(113,197,229,255),(219,247,255,255),(81,165,208,255)]
d.polygon([(8,29),(15,3),(23,30)],fill=palette[1],outline=palette[3]); d.polygon([(15,3),(19,26),(15,29),(8,29)],fill=palette[2]); d.polygon([(15,3),(23,30),(19,26)],fill=palette[0]); d.line((15,5,14,25),fill=WHITE)
d.polygon([(37,28),(43,7),(51,29)],fill=palette[1],outline=palette[3]); d.polygon([(43,7),(46,26),(43,29),(37,28)],fill=palette[2]); d.polygon([(43,7),(51,29),(46,26)],fill=palette[0]); d.line((43,9,42,24),fill=WHITE)
# luminous core facets
for p in [(15,12),(14,17),(43,14),(42,19)]: d.point(p,fill=ICE)
save(im,'entity/end_crystal/end_crystal.png')
# Animated end crystal beam source, single small static texture to keep overhead negligible.
im=Image.new('RGBA',(16,16),(0,0,0,0)); d=ImageDraw.Draw(im)
for y in range(16):
  x=7+(y%3==0)
  d.point((x,y),fill=(123,208,239,210)); d.point((x-1,y),fill=(64,140,196,100))
save(im,'entity/end_crystal/end_crystal_beam.png')
# GUI art: 256 atlas, with branded inventory panel inside vanilla 176x166 region.
im=Image.new('RGBA',(256,256),(0,0,0,0)); d=ImageDraw.Draw(im)
d.rectangle((0,0,175,165),fill=(28,39,57,255),outline=(9,17,30,255))
d.rectangle((1,1,174,164),outline=(111,143,166,255)); d.rectangle((3,3,172,162),fill=(39,51,69,255),outline=(17,28,44,255))
d.line((4,4,171,4),fill=(105,126,147,255)); d.line((4,160,171,160),fill=(18,28,43,255))
# restrained ornament corners and slim J7yx brand plaque within bottom-right empty strip
for x,y in [(4,4),(169,4),(4,157),(169,157)]: d.point((x,y),fill=ICE)
d.rectangle((132,151,169,159),fill=(17,29,48,255),outline=(73,127,165,255))
# Pixel-font wordmark
font5=ImageFont.load_default()
try:
  d.text((137,151),'J7yx',font=font5,fill=(211,239,250,255),stroke_width=0)
except Exception: pass
save(im,'gui/container/inventory.png')
# UI sprites and HUD icons
im=Image.new('RGBA',(182,22),(0,0,0,0)); d=ImageDraw.Draw(im)
d.rectangle((0,0,181,21),fill=(15,24,39,224),outline=(144,178,199,255)); d.rectangle((1,1,180,20),outline=(44,65,88,255)); d.line((3,2,178,2),fill=(100,133,158,255))
for x in range(22,182,20): d.line((x,4,x,18),fill=(32,47,68,255))
save(im,'gui/sprites/hud/hotbar.png')
im=Image.new('RGBA',(24,24),(0,0,0,0)); d=ImageDraw.Draw(im); d.rectangle((1,1,22,22),outline=ICE,width=1); d.rectangle((2,2,21,21),outline=(83,167,207,255)); save(im,'gui/sprites/hud/hotbar_selection.png')
im=Image.new('RGBA',(182,5),(0,0,0,0)); d=ImageDraw.Draw(im); d.rectangle((0,1,181,4),fill=(18,29,45,210),outline=(117,155,180,255)); save(im,'gui/sprites/hud/experience_bar_background.png')
im=Image.new('RGBA',(182,5),(0,0,0,0)); d=ImageDraw.Draw(im); d.rectangle((0,1,181,3),fill=(94,184,225,255)); d.line((0,1,181,1),fill=ICE); save(im,'gui/sprites/hud/experience_bar_progress.png')
# Classic white crosshair, unchanged in color and clean at native scale.
im=Image.new('RGBA',(15,15),(0,0,0,0)); d=ImageDraw.Draw(im); d.rectangle((7,2,7,5),fill=WHITE); d.rectangle((7,9,7,12),fill=WHITE); d.rectangle((2,7,5,7),fill=WHITE); d.rectangle((9,7,12,7),fill=WHITE); d.point((7,7),fill=WHITE); save(im,'gui/sprites/hud/crosshair.png')
# Hearts / hunger / armor in native dimensions
for typ in ['full','half','empty']:
  im=Image.new('RGBA',(9,9),(0,0,0,0)); d=ImageDraw.Draw(im)
  c={'full':(213,69,82,255),'half':(213,69,82,255),'empty':(64,69,77,255)}[typ]
  d.point((2,1),fill=c); d.point((3,1),fill=c); d.point((6,1),fill=c); d.point((7,1),fill=c); d.line((1,2,8,2),fill=c); d.line((1,3,8,3),fill=c); d.line((2,4,7,4),fill=c); d.line((3,5,6,5),fill=c); d.line((4,6,5,6),fill=c)
  if typ=='half': d.rectangle((5,1,8,4),fill=(65,71,82,255))
  d.point((2,2),fill=WHITE if typ!='empty' else (113,122,132,255))
  save(im,f'gui/sprites/hud/heart/{typ}.png')
for name in ['full','half','empty']:
  im=Image.new('RGBA',(9,9),(0,0,0,0)); d=ImageDraw.Draw(im); c=BLUE if name!='empty' else (68,76,87,255)
  d.polygon([(1,1),(7,1),(8,3),(7,7),(4,8),(1,7),(0,3)],fill=c,outline=(213,230,239,255) if name!='empty' else (119,131,143,255))
  if name=='half': d.rectangle((5,1,8,7),fill=(68,76,87,255))
  d.point((2,2),fill=ICE); save(im,f'gui/sprites/hud/armor_{name}.png')
for name in ['full','half','empty']:
  im=Image.new('RGBA',(9,9),(0,0,0,0)); d=ImageDraw.Draw(im); c=(190,134,73,255) if name!='empty' else (67,72,79,255)
  d.ellipse((1,1,7,7),fill=c,outline=(241,205,138,255) if name!='empty' else (115,120,127,255)); d.line((4,5,6,8),fill=(116,76,41,255),width=1); d.point((2,2),fill=WHITE)
  if name=='half': d.rectangle((5,1,8,7),fill=(67,72,79,255))
  save(im,f'gui/sprites/hud/food_{name}.png')
# Pack icon, crisp custom pixel identity and integrated title.
icon=Image.new('RGBA',(128,128),(16,29,49,255)); d=ImageDraw.Draw(icon)
d.rectangle((4,4,123,123),outline=ICE,width=2); d.rectangle((9,9,118,118),outline=(55,103,139,255),width=1)
d.polygon([(25,27),(103,27),(103,78),(90,91),(64,106),(38,91),(25,78)],fill=(27,52,82,255),outline=BLUE)
d.line((36,43,64,64,92,43),fill=ICE,width=5); d.line((43,50,64,66,85,50),fill=(90,177,220,255),width=2); d.polygon([(58,66),(64,60),(70,66),(64,73)],fill=WHITE)
# Logo text using a compact bitmap-looking font
try:
  f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',22)
except Exception: f=ImageFont.load_default()
d.text((35,78),'J7yx',font=f,fill=WHITE,stroke_width=1,stroke_fill=NAVY)
d.text((28,108),'100 FOLLOWERS',font=ImageFont.load_default(),fill=ICE)
icon.save(PACK/'pack.png',optimize=True)
# Vanilla title-screen panorama cube faces: an understated dusk-blue mountain scene.
# No custom models or effects; each face is a small static 256px image.
for face in range(6):
  pano=Image.new('RGBA',(256,256),(0,0,0,255)); pp=pano.load()
  top=(15+face*2,31+face*3,59+face*4); horizon=(112,166,202)
  for y in range(256):
    t=y/255
    c=tuple(int(top[k]*(1-t)+horizon[k]*t) for k in range(3))
    for x in range(256): pp[x,y]=(*c,255)
  pd=ImageDraw.Draw(pano)
  # sparse pinprick stars high in frame; deterministic orientation per face
  for i in range(26):
    x=(i*47+face*31)%256; y=(i*29+face*13)%115
    pd.point((x,y),fill=(197,232,250,210) if i%4==0 else (157,197,224,150))
  # Low, stepped cloud ribbons
  for j in range(3):
    x=(j*91+face*19)%210; y=100+j*23
    pd.rectangle((x,y,x+48,y+3),fill=(193,222,239,70))
    pd.rectangle((x+9,y-4,x+37,y-1),fill=(209,233,245,85))
  # distant mountain and foreground ridge silhouettes
  pd.polygon([(0,190),(35,149+(face*7)%20),(69,186),(110,139+(face*5)%23),(157,185),(202,145+(face*3)%19),(256,190),(256,256),(0,256)],fill=(46,78,111,255))
  pd.polygon([(0,212),(42,184),(79,211),(130,174+(face*4)%18),(171,211),(220,181),(256,209),(256,256),(0,256)],fill=(27,48,75,255))
  pd.line((0,214,42,186,79,213,130,176+(face*4)%18,171,213,220,183,256,211),fill=(118,183,216,255),width=1)
  save(pano,f'gui/title/background/panorama_{face}.png')
# OptiFine-only sky: compact gradient with soft low-density block-cloud banks.
sky=Image.new('RGBA',(512,256),(0,0,0,255)); p=sky.load()
for y in range(256):
  t=y/255
  top=(31,75,127); bottom=(165,211,235)
  base=tuple(int(top[i]*(1-t)+bottom[i]*t) for i in range(3))
  for x in range(512): p[x,y]=(*base,255)
d=ImageDraw.Draw(sky)
# Sparse soft stepped clouds, rendered as low contrast clustered pixels.
for bx,by,bw,bh in [(35,77,92,12),(170,108,114,10),(331,69,91,13),(390,143,75,9),(86,174,73,8)]:
  for row in range(0,bh,4):
    xoff=4 if (row//4)%2 else 0
    d.rectangle((bx+xoff,by+row,bx+bw-3,by+row+2),fill=(231,244,251,190))
  d.line((bx+6,by,bx+bw-9,by),fill=(255,255,255,215),width=1)
optidir=PACK/'assets/minecraft/optifine/sky/world0'; optidir.mkdir(parents=True,exist_ok=True)
sky.save(optidir/'sky0.png',optimize=True)
(optidir/'sky0.properties').write_text('''source=./sky0.png\nstartFadeIn=06:00\nendFadeIn=07:00\nstartFadeOut=18:00\nendFadeOut=19:00\nblend=replace\nrotate=true\nspeed=1\n''')
# Metadata and friendly install/use documentation
meta={'pack':{'pack_format':75,'min_format':[75,0],'max_format':[75,0], 'description':'§bJ7yx §f100 Follower Pack §8| §7Clean 16x PvP • Java 1.21.11'}}
(PACK/'pack.mcmeta').write_text(json.dumps(meta,indent=2)+'\n')
(PACK/'README.txt').write_text('''J7yx – 100 FOLLOWER SPECIAL\nMinecraft Java Edition 1.21.11 • Resource pack format 75 • Native 16x art\n\nINSTALL\n1. Move J7yx-100-Follower-Pack.zip into .minecraft/resourcepacks\n2. In Minecraft: Options > Resource Packs > activate J7yx 100 Follower Pack\n\nDESIGN\nA restrained vanilla-edit palette of silver, white, ice blue and navy. Swords retain\nvanilla length; the crosshair stays white. The pack includes custom item art, armor\ntextures, low-profile fire, blue hit particles, end crystal, shield, HUD accents, a\nbranded inventory panel and a custom icon.\n\nCOMPATIBILITY / PERFORMANCE\nBuilt for Java 1.21.11 (pack format 75). Texture art stays at native item/block/UI\nresolutions; the only larger image is the OptiFine skybox. There are no shaders,\ncustom models, scripts, or heavy animated atlases. Vanilla defaults remain in place\nfor assets not intentionally retextured. OptiFine custom skies are optional; the\npack otherwise works as a normal vanilla Java resource pack.\n\nNOTES\nLow fire is achieved by reducing the visible flame texture, not changing game logic.\nLow shield is a compact shield face design; shield blocking geometry remains vanilla.\nCustom sound replacement is intentionally omitted so the pack keeps vanilla audio\nand avoids unnecessary bundled files. The pack does not promise FPS increases.\n''')
# Deterministic installable zip; archive root has pack.mcmeta, pack.png, assets.
zip_path=ROOT/'J7yx-100-Follower-Pack.zip'
with zipfile.ZipFile(zip_path,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for path in sorted(PACK.rglob('*')):
    if path.is_file(): z.write(path,path.relative_to(PACK).as_posix())
print(f'Built {zip_path} ({zip_path.stat().st_size:,} bytes), {sum(1 for p in PACK.rglob("*") if p.is_file())} files')
