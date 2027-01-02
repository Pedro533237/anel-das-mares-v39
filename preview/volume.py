"""Extract a 3D window of actual server blocks for the illustrative renderer."""
import sys,struct
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tests'))
from common import *
d=World(sys.argv[1])
x,z,r=map(int,sys.argv[2:5])
x0,z0=max(-1024,x-r),max(-1024,z-r);x1,z1=min(1023,x+r),min(1023,z+r)
if len(sys.argv)==8:x0,z0,x1,z1=x,z,int(sys.argv[6]),int(sys.argv[7])
blocks={'grass_block':1,'stone':2,'dirt':3,'coarse_dirt':3,'andesite':4,'granite':5,'diorite':6,'gravel':7,'calcite':8,'water':9,'ice':10,'packed_ice':10,'blue_ice':10,'snow_block':11,'snow':11,'powder_snow':11,'oak_leaves':12,'birch_leaves':13,'dark_oak_leaves':14,'spruce_leaves':15,'jungle_leaves':16,'cherry_leaves':17,'pale_oak_leaves':18,'acacia_leaves':19,'sand':20,'sandstone':21,'red_sand':22,'terracotta':23,'orange_terracotta':24,'yellow_terracotta':25,'white_terracotta':26,'red_terracotta':27,'brown_terracotta':28,'light_gray_terracotta':29,'birch_log':30,'red_mushroom_block':31,'brown_mushroom_block':32,'mushroom_stem':33,'podzol':34,'mud':35,'lava':36,'moss_block':37,'dirt_path':38,'mycelium':39,'cobblestone':40,'mossy_cobblestone':41,'cactus':42,'bamboo':42,'red_poplar_leaves':53,'orange_poplar_leaves':54,'yellow_poplar_leaves':55}
def kind(n,t):
 if n in blocks:return blocks[n]
 if n.startswith("snow") or n=="white_carpet":return 11
 if n.endswith(("_door","_trapdoor","_wall")):return 40
 if t==0:return 0
 if t in [2,3]:return 9
 if n.endswith(('_log','_stem','_wood','_fence')):return 43
 if n.endswith('_leaves'):return 12
 if 'planks' in n or 'stairs' in n or 'slab' in n:return 44
 if n.endswith('_ore') or 'deepslate' in n or 'tuff' in n:return 4
 if n.endswith('terracotta'):return 23
 if n in ('rooted_dirt','muddy_mangrove_roots'):return 3
 return 0
lut=np.array([kind(n,t)for n,t in zip(d.name,d.cat)],'u1')
import re
for line in (d.d/'states.txt').read_text().splitlines():
 m=re.match(r'(\d+) \d+ snow .*layers=(\d+)',line)
 if m:lut[int(m[1])]=44+int(m[2])
y0=43;y1=251
a=lut[d.region(x0,z0,x1,z1,y0,y1)]
with open(sys.argv[5],'wb') as out:
 out.write(struct.pack('6i',x0,y0,z0,x1-x0+1,y1-y0+1,z1-z0+1))
 out.write(a.tobytes())
