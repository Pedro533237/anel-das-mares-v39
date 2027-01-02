from common import *
from margem import ler,DEST
from scipy import ndimage as nd
from collections import Counter
d=World(sys.argv[1])
h,w,_=plan()
s=ler(DEST,'quart')[31]
prior=ler(root/'inputs/v57','quart')[31]
changed=((s!=prior)&(s==49)).repeat(4,0).repeat(4,1)
near=nd.binary_dilation(w>0)&(w==0)
lut={int(i):n for i,n in [line.split() for line in (d.d/'biomes.txt').read_text().splitlines()]}
items=Counter(); shore=Counter();samples=0
seen=bad=0
edge_blocks=Counter()
for j,i in zip(*np.where(changed.reshape(128,16,128,16).any(axis=(1,3)))):
 sl=np.s_[16*j:16*j+16,16*i:16*i+16]
 raw=np.frombuffer(zlib.decompress((d.d/f'{i-64}_{j-64}.bin').read_bytes()),'>u2')
 blocks=raw[:98304].reshape(384,16,16)
 biomes=raw[101376:].reshape(384,16,16)
 y=h[sl]+64
 z,x=np.where(changed[sl]&(w[sl]==0))
 ids=biomes[y[z,x],z,x]
 items.update(lut[b] for b in ids)
 coast=near[sl][z,x]
 shore.update(lut[b] for b in ids[coast])
 solid=np.isin(d.name,['grass_block','red_sand','sand','gravel','terracotta','orange_terracotta','red_sandstone','stone','dirt'])[blocks]
 top=383-np.argmax(solid[::-1],axis=0)
 edge_blocks.update(d.name[blocks[top[z,x],z,x]][coast])
 inner=changed[sl]&(w[sl]==0)&(h[sl]<80)
 seen+=int(changed[sl].sum())
 samples+=int(np.isin(d.name,['red_sand','terracotta','orange_terracotta'])[blocks[123:144,inner]].sum())
assert seen==int(changed.sum())
assert np.array_equal(w,ler(root/'inputs/v57','plan')[1])
report=dict(changed=seen,biomes=items,by_water=shore,materials=edge_blocks,red_sand_or_clay=samples)
bad=sum(shore[k] for k in ['minecraft:jungle','minecraft:sparse_jungle'])
write(sys.argv[2],report,bad or edge_blocks["grass_block"] or not samples or not shore['minecraft:badlands'])
