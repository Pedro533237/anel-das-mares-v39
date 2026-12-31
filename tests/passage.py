"""Travel through the actual new taiga from the igloo to the upper river."""
from common import *
from collections import deque
from scipy import ndimage as nd
import re
d=World(sys.argv[1])
h,w,_=plan()
z,x=np.mgrid[-703:-415,-270:-102]
a=d.region(-270,-703,-103,-416,60,163)
soil=np.isin(d.name,['grass_block','dirt','coarse_dirt','podzol','rooted_dirt','dirt_path'])
rock=np.isin(d.name,['stone','gravel','andesite','granite','diorite','calcite'])
support=(soil|rock|(d.name=='snow_block'))[a]
ground=163-np.argmax(support[::-1],axis=0)
valid=support.any(axis=0)&(ground<=160)
ij=np.indices(x.shape)
def layer(dy):return a[(ground+dy-60).clip(0,len(a)-1),*ij]
flat=np.isin(d.name,['air','short_grass','fern','dandelion','poppy','tall_grass','large_fern'])
for line in (d.d/'states.txt').read_text().splitlines():
 m=re.match(r'(\d+) \d+ snow .*layers=1\]',line)
 if m:flat[int(m[1])]=True
above=d.name[layer(2)]
top=d.name[layer(3)]
walk=valid & flat[layer(1)]&np.isin(above,['air','tall_grass','large_fern'])&(ground<=98)
walk[[0,-1],:]=False;walk[:,[0,-1]]=False
# Look up generated biome samples, not just the input mask.
ids={int(line.split()[0]):line.split()[1] for line in (d.d/'biomes.txt').read_text().splitlines()}
taiga=np.zeros(x.shape,bool)
for i in range(-17,-6):
 for j in range(-44,-25):
  mask=(x//16==i)&(z//16==j)
  if not mask.any():continue
  q=d.read(i,j)[1]
  taiga[mask]=q[(ground[mask]+64)//4,(z[mask]%16)//4,(x[mask]%16)//4]==next(i for i,k in ids.items() if k=='minecraft:taiga')
# The central part of the route must stay in the new green biome.
walk[(z>=-628)&(z<=-527)&~taiga]=False
start=(x+173)**2+(z+428)**2<=12**2
q=deque(map(tuple,np.argwhere(walk&start)))
prev={t:None for t in q}
route=[]
while q:
 t=q.popleft()
 i,j=t
 if z[t]<=-672 and -161<=x[t]<=-128:
  while t is not None:
   route.append([int(x[t]),int(ground[t]+1),int(z[t])]);t=prev[t]
  route.reverse();break
 for n in [(i-1,j),(i,j-1),(i,j+1),(i+1,j)]:
  if n in prev or not walk[n] or abs(ground[n]-ground[t])>1:continue
  if ground[n]!=ground[t] and top[n if ground[n]<ground[t] else t]!='air':continue
  prev[n]=t;q.append(n)
# Check snow and spruce trunks on the floor of the central strip.
core=taiga&(z<=-524)&(z>=-632)&(x<-132)&(x>-235)&valid
snow=(d.name[layer(0)]=='snow_block')|np.isin(d.name[layer(1)],['snow','powder_snow','snow_block'])
stems=(d.name[layer(1)]=='spruce_log')
record=dict(taiga_columns=int(core.sum()),median_y=float(np.median(ground[core])),snow_columns=int(snow[core].sum()),spruce_columns=int(stems[core].sum()),route_length=len(route),reached_z=int(min(z[t] for t in prev)),route=route)
# The biome lattice is sampled every four blocks. Check that any snow in the
# warm passage stays on that boundary, including the Voronoi interpolation.
edge_distance=nd.distance_transform_edt(taiga)
record['snow_max_edge_distance']=float(edge_distance[core&snow].max(initial=0))
record['interior_snow_columns']=int(np.count_nonzero(core&snow&(edge_distance>3)))
# Confirm the two western summits and the east ridge at three positions.
peaks=[]
passed=True
for cx,cz,lo,hi in [(-314,-558,205,250),(-282,-437,166,200),(-115,-457,92,133),(-84,-554,175,187),(-45,-690,93,140)]:
 b=d.region(cx-14,cz-14,cx+14,cz+14,60,249)
 s=(soil|rock|np.isin(d.name,['snow_block','packed_ice','ice','powder_snow']))[b]
 y=249-s[::-1].argmax(axis=0)
 peak=int(y[s.any(axis=0)].max())
 sc=int(np.isin(d.name,['snow','snow_block','powder_snow'])[b[lo-60:]].any(axis=0).sum())
 peaks.append(dict(center=[cx,cz],height=peak,snow=sc))
 passed &= lo<=peak<=hi and (lo<160 or sc>20)
record['summits']=peaks
write(sys.argv[2],record,not(passed and not record['interior_snow_columns'] and len(route)>240 and core.sum()>4000 and record['median_y']<80 and record['snow_columns']<.06*core.sum() and record['spruce_columns']>40))
