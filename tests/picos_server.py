from common import *
from surface import inspect
from margem import ler
d=World(sys.argv[1])
h,w,_=plan()
old=ler(root/'inputs/v57','plan')[0]
changed=h>old
seen=np.zeros_like(changed)
peaks=json.loads((root/'results/picos58.json').read_text())
lut={int(i):n for i,n in [line.split() for line in (d.d/'biomes.txt').read_text().splitlines()]}
bad=d.heights()
for name,r in peaks.items():
 x,z,y=r['x'],r['z'],r['y']
 b=d.read(x//16,z//16)[1]
 r['biome']=lut[int(b[(y+64)//4,(z%16)//4,(x%16)//4])]
 col=d.region(x,z,x,z,0,225)[:,0,0]
 r['top']=int(np.flatnonzero(d.cat[col]==1)[-1])
 r['block']=d.name[col[r['top']]]
 print(name,r)
 bad+=r['biome']!='minecraft:stony_peaks' or abs(r['top']-y)>3
for i,j,k,l in [(-37,-19,-19,-6),(16,5,49,26)]:
 sl=np.s_[j*16+1024:16*l+1040,i*16+1024:k*16+1040]
 seen[sl]=1
 a=d.region(16*i,16*j,16*k+15,16*l+15,0,222)
 hh=h[sl];m=changed[sl]
 v=d.cat[a]
 water=inspect(v,hh,w[sl])
 bad+=sum(int(masks.sum()) for masks in water.values())
 ground=np.isin(d.name,['stone','calcite','andesite','diorite','granite','gravel','dirt','grass_block','coal_ore','iron_ore','emerald_ore'])[a]
 top=d.name[a[222-np.argmax(ground[::-1],axis=0),*np.indices(hh.shape)]]
 high=m&(hh>=114)
 snow=int(np.isin(d.name,['snow','snow_block','powder_snow'])[a[:,m]].sum())
 print('snow',snow,'high',high.sum(),'calcite',int((top[high]=='calcite').sum()),'stone',int((top[high]=='stone').sum()),'water',sum(int(v.sum()) for v in water.values()))
 bad+=snow or int((top[high]=='stone').mean()<.5)
assert not np.any(changed&~seen)
write(sys.argv[2],dict(errors=int(bad),changed_columns=int(changed.sum()),summits=peaks),bad)
