"""The two river ends must be joined through open water with space on either side."""
from common import *
from scipy import ndimage as nd
from ranges import MESAS,RIVER,SPURS
d=World(sys.argv[1])
h,w,_=plan()
old=np.frombuffer(gzip.open(root/'inputs/plan45.gz').read(),'u1').reshape(3,2048,2048)
mask=(w>0)&(old[1]==0)
z,x=np.where(mask)
x-=1024;z-=1024
i,j=z.min(),x.min()
r=np.s_[1024+i:z.max()+1025,1024+j:x.max()+1025]
a=d.region(j,i,x.max(),z.max(),52,64)
fluid=d.cat[a]==2
dry=int((mask[r]&~fluid[10]).sum())
route=mask[r]&fluid[10]&np.all(d.cat[a[11:]]==0,axis=0)
lab,n=nd.label(nd.binary_erosion(route,np.ones((3,3))))
ends=[int(lab[b-i,a-j]) for a,b,_ in RIVER]
villages=[v.split()[:4] for v in (d.d/'starts.tsv').read_text().splitlines() if v.split()[2]=='village_snowy']
fail=dry or min(ends)==0 or len(set(ends))!=1 or villages!=[['-30','-35','village_snowy','87']]
terrain=np.array([s.endswith('terracotta') or s in ['red_sand','stone','grass_block','dirt','coarse_dirt','gravel'] for s in d.name])
def highest(x,z,r):
 m=terrain[d.region(x-r,z-r,x+r,z+r,60,213)]
 return int(60+np.where(m)[0].max())
face=highest(-214,-481,14)
fail=fail or not 110<=face<146
depth=62-h[r][mask[r]]
peaks=[highest(x,z,20) for x,z,*_ in MESAS]
fail=fail or any(abs(y-v[2])>12 for y,v in zip(peaks,MESAS))
biomes={int(k):n for k,n in [l.split() for l in (d.d/'biomes.txt').read_text().splitlines()]}
spurs=[]
for x,z in SPURS:
 a=d.read(x//16,z//16)[1]
 b=biomes[int(a[(int(h[z+1024,x+1024])+64)//4,z%16//4,x%16//4])]
 spurs.append([x,z,highest(x,z,13),b])
fail=fail or sum(t[-1]=='minecraft:eroded_badlands' and t[2]>100 for t in spurs)<4
write(sys.argv[2],dict(front_peak=face,planned_depth=[int(depth.min()),float(np.median(depth)),int(depth.max())],wet_columns=int(mask.sum()),missing_source=dry,connected_cross_sections=ends,starts=villages,mesa_tops=peaks,eroded=spurs),fail)
