"""Check a pass on real terrain, not tree canopy or a projected height field."""
from common import *
from collections import deque
from pass_west import PATH
from scipy.interpolate import PchipInterpolator
import re
d=World(sys.argv[1])
z,x=np.mgrid[-596:-433,-523:-263]
ar=d.region(x.min(),z.min(),x.max(),z.max(),57,249)
natural=['dirt_path','stone','grass_block','snow_block','dirt','podzol','calcite','coarse_dirt','rooted_dirt','gravel','andesite','diorite','granite','packed_ice','ice']
soil=np.isin(d.name,natural)[ar]
ground=249-np.argmax(soil[::-1],axis=0)
rows,cols=np.indices(ground.shape)
def layer(plus):return ar[(ground+plus-57).clip(0,len(ar)-1),rows,cols]
path=np.array(PATH)
line=PchipInterpolator(path[:,0],path[:,1])(x)
delta=np.abs(z-line)
main=(x>=-416)&(x<=-339)&(delta<=10)
old=np.frombuffer(gzip.open(root/'inputs/plan44.gz').read(),'u1').reshape(3,2048,2048)[0][z+1024,x+1024]
plan_y=plan()[0][z+1024,x+1024]
simple=np.isin(d.name,['air','fern','large_fern','short_grass','tall_grass','sweet_berry_bush','dandelion','poppy'])
feet=simple.copy()
for l in (d.d/'states.txt').read_text().splitlines():
 m=re.match(r'(\d+) \d+ snow .*layers=1\]',l)
 if m:feet[int(m[1])]=True
walk=feet[layer(1)]&simple[layer(2)]&((delta<28)|((x<-386)&(z<=-465)))&(ground<=110)&soil.any(axis=0)
walk[:,[0,-1]]=False
walk[[0,-1]]=False
q=deque(map(tuple,np.argwhere(walk&(x==-330)&(delta<=9))))
prev={k:None for k in q}
route=[]
while q:
 i,j=q.popleft()
 if (x[i,j]+480)**2+(z[i,j]+560)**2<24**2:
  k=(i,j)
  while k is not None:
   route.append([int(x[k]),int(ground[k]+1),int(z[k])])
   k=prev[k]
  route.reverse()
  break
 for k in ((i+1,j),(i-1,j),(i,j+1),(i,j-1)):
  if k in prev or not walk[k] or abs(ground[k]-ground[i,j])>1:continue
  if ground[k]!=ground[i,j]:
   r,c=k if ground[k]<ground[i,j] else (i,j)
   if d.name[ar[ground[r,c]+3-57,r,c]]!='air':continue
  prev[k]=(i,j);q.append(k)
stems=d.name[layer(1)]=='spruce_log'
snow=np.isin(d.name[layer(1)],['snow','snow_block'])|(d.name[layer(0)]=='snow_block')
def span(a):return [int(a[main].min()),float(np.median(a[main])),int(a[main].max())]
# Trees intercept snowfall. Test the exposed floor separately from total
# cover and report the ground count including shaded soil for comparison.
sheltered=np.isin(d.name,['spruce_leaves','spruce_log'])[ar].any(axis=0)
covered=np.isin(d.name,['snow','snow_block','powder_snow'])[ar].any(axis=0)
open_floor=main&~sheltered
r=dict(open_cols=int(open_floor.sum()),open_snow=int(snow[open_floor].sum()),covered=int(covered[main].sum()),cols=int(main.sum()),before=span(old),target=span(plan_y),ground=span(ground),spruce=int(stems[main].sum()),snow=int(snow[main].sum()),route_length=len(route),route=route)
# The server records biome IDs for every block after terrain decoration.
ids={int(a):b for a,b in (v.split() for v in (d.d/'biomes.txt').read_text().splitlines())}
samples=np.zeros(ground.shape,'i4')
for cx in np.unique(x//16):
 for cz in np.unique(z//16):
  which=(x//16==cx)&(z//16==cz)
  raw=np.frombuffer(zlib.decompress((d.d/f'{cx}_{cz}.bin').read_bytes()),'>u2')
  full=raw[101376:].reshape(384,16,16)
  samples[which]=full[ground[which]+64,z[which]%16,x[which]%16]
def biomes(area):
 return {ids[int(i)]:int(n) for i,n in zip(*np.unique(samples[area],return_counts=True))}
r['floor_biomes']=biomes(main)
r['flank_biomes']=biomes((x>=-416)&(x<=-339)&(delta>10)&(delta<34)&(ground<=120))
ok=(r['floor_biomes'].get('minecraft:snowy_taiga',0)>.80*r['cols'] and r['flank_biomes'].get('minecraft:grove',0)>100 and r['before'][1]-r['target'][1]>45 and r['ground'][2]<=105 and r['ground'][0]>=68 and r['spruce']>=10 and r['open_cols']>500 and r['open_snow']>.9*r['open_cols'] and r['covered']>.9*r['cols'] and len(route)>145)
write(sys.argv[2],r,not ok)
