from PIL import Image, ImageDraw
from pathlib import Path
import sys, random, math
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from ui.terrain_autotile import *

out = ROOT / 'assets' / 'terrains' / 'autotile'
out.mkdir(parents=True, exist_ok=True)
size=48
rng=random.Random(1291)
# Low contrast periodic texture. Sparse small tufts; pixel art, not photographic noise.
grass=Image.new('RGBA',(size,size)); px=grass.load()
for y in range(size):
 for x in range(size):
  v=round(1.1*math.cos(2*math.pi*x/48)*math.sin(2*math.pi*y/48)+rng.choice([-1,0,0,0,1]))
  px[x,y]=(126+v,145+v,85+v,255)
for x,y in [(6,8),(31,6),(20,17),(42,23),(10,31),(30,37),(44,43),(18,45)]:
 for dx,dy,c in [(-1,0,(116,135,76)),(0,0,(116,135,76)),(1,-1,(137,156,95)),(0,-1,(137,156,95)),(-1,-2,(134,153,92))]:
  px[(x+dx)%48,(y+dy)%48]=(*c,255)
grass.save(out/'grass_soft.png')
# Periodic staggered cobble paving, muted warm stone; wraps at all edges.
paving=Image.new('RGBA',(48,48),(133,125,106,255)); d=ImageDraw.Draw(paving)
# Non-identical courses and irregular stone widths, periodic along both axes.
rows = [7, 9, 8, 7, 9, 8]
y = 0
for row, height in enumerate(rows):
 widths = [9, 11, 8, 10, 10]
 rng.shuffle(widths)
 x = rng.randrange(0, 12)
 for width in widths:
  v=rng.choice([-10,-6,-3,0,3,6,9]); base=(167+v,162+v,144+v,255); hi=(181+v,176+v,157+v,255); sh=(148+v,143+v,126+v,255)
  # 1-pixel joints, bevels, and variable proportions.
  for offset in (-48,0,48):
   l=x+offset; r=l+width-2; t=y+1; b=y+height-2
   d.polygon([(l+1,t),(r-1,t),(r,t+1),(r,b-1),(r-1,b),(l+1,b),(l,b-1),(l,t+1)],fill=base)
   d.line([(l+1,t),(r-1,t)],fill=hi,width=1)
   d.line([(l+1,b),(r-1,b)],fill=sh,width=1)
  x+=width
 y+=height
# All connected edges use the same paving phase. Border margins only on exposed sides.
# Internal diagonal gaps use rounded cuts instead of square seams.
for mask in ROAD_MASKS:
 im=Image.new('RGBA',(48,48)); data=im.load()
 for y in range(48):
  for x in range(48):
   # Signed distance to exposed edges; small continuous irregularity.
   distances=[]
   # taper jitter to zero at the tile boundaries; shared edge continuity.
   jx=math.sin(2*math.pi*x/47)*1.15
   jy=math.sin(2*math.pi*y/47)*1.15
   if not mask&N: distances.append(y-5+jx)
   if not mask&E: distances.append(47-x-5+jy)
   if not mask&S: distances.append(47-y-5+jx)
   if not mask&W: distances.append(x-5+jy)
   # Cut a rounded inner corner when its diagonal is absent. At the edge
   # the notch matches the exposed margin of the adjacent tile.
   for bit,sides,cx,cy in [(NE,N|E,47,0),(SE,S|E,47,47),(SW,S|W,0,47),(NW,N|W,0,0)]:
    if mask&sides==sides and not mask&bit:
     distances.append(math.hypot(x-cx,y-cy)-5)
   edge=min(distances,default=100)
   if edge<0: continue
   # Subtle warm earth lip; keep it within the road polygon.
   if edge<2:
    data[x,y]=(143,132,101,255)
   elif edge<3.3:
    data[x,y]=(159,149,120,255)
   else:
    data[x,y]=paving.getpixel((x,y))
 im.save(out/f'{road_asset_name(mask)}.png')
print('Generated',len(ROAD_MASKS),'road tiles and grass')
