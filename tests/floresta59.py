"""Amostragem da superfície por bloco, após o deslocamento vanilla dos biomas."""
from common import *
from margem import ler,DEST
from picos58 import build
from scipy import ndimage as nd
d=World(sys.argv[1])
old=build()['quart'][31]==36
new=ler(DEST,'quart')[31]==36
h,w,_=plan()
biomes={n:int(i) for i,n in [line.split() for line in (d.d/'biomes.txt').read_text().splitlines()]}
area=np.s_[560:1120,1168:1872]
field=np.zeros_like(h)-1
leaves=np.zeros(h.shape,bool)
lut=np.isin(d.name,['red_poplar_leaves','yellow_poplar_leaves','orange_poplar_leaves'])
z,x=np.indices((16,16))
for j in range(-29,6):
 for i in range(9,53):
    r=np.s_[1024+16*j:1040+16*j,1024+16*i:1040+16*i]
    data=np.frombuffer(zlib.decompress((d.d/f'{i}_{j}.bin').read_bytes()),'>u2')
    field[r]=data[101376:].reshape(384,16,16)[np.maximum(62,h[r])+64,z,x]
    leaves[r]=lut[data[:98304].reshape(384,16,16)[120:285]].any(axis=0)
is_new=field==biomes['minecraft:dappled_forest']
old=old.repeat(4,0).repeat(4,1)
new=new.repeat(4,0).repeat(4,1)
assert (field[old|new]>=0).all()
lab,n=nd.label(new)
assert n==3
centres=[]
for k in range(1,n+1):
 m=lab==k
 b,a=np.unravel_index(nd.distance_transform_edt(m).argmax(),m.shape)
 assert is_new[b,a] and leaves[m].sum()>0
 centres.append(dict(x=int(a-1024),z=int(b-1024),y=int(h[b,a]),poplar_columns=int(leaves[m].sum())))
report=dict(old_columns=int(old.sum()),old_dappled=int(is_new[old].sum()),old_poplar=int(leaves[old].sum()),old_dark_forest=int((field[old]==biomes['minecraft:dark_forest']).sum()),new_surface=int(is_new.sum()),centres=centres,height_errors=d.heights())
write(sys.argv[2],report,report['old_dappled'] or report['old_poplar'] or report['height_errors'] or report['new_surface']<34000)
