from surface import inspect
import numpy as np
from common import *
from scipy import ndimage as nd
h,w,_=plan()
assert h.shape==(2048,2048) and np.all(w[h<62]==62)
assert np.array_equal(np.unique(w),[0,62])
assert np.all(h[w>0]<w[w>0])
assert len(set((x,z) for _,x,z,b in planned))==len(planned)==54
for x,z in [(20,-55),(-43,12),(52,40),(-310,508)]:
    assert w[z+1024,x+1024]==62 and h[z+1024,x+1024]<=60
assert not ((nd.maximum_filter(w,size=3)>0)&(w==0)&(h<62)).any()
# Water on one side, dry air in both Y=16 and Y=62 on the other side of x=512.
t=np.full((3,514),58,dtype='i2')
q=np.full(t.shape,62,dtype='i2')
a=np.ones((72,3,514),'u1')
a[59:63]=2
assert not any(m.any() for m in inspect(a,t,q).values())
a[[16,62],1,512]=0
result=inspect(a,t,q)
assert result['dry'][1,512] and result['spill'][1,512]
a[58,2,511]=0
assert inspect(a,t,q)['bed_air'][2,511]
print('OK - 54 starts, sea level, wet edges and synthetic defects')

# Verify a small, dry, step-limited approach in the global density mask.
from collections import deque
paths=json.loads((root/"inputs/entrances.json").read_text())
foot,roof,guard=np.frombuffer(gzip.open(root/"resources/anel/access.gz").read(),"u1").reshape(3,2048,2048).astype("i2")
active=foot>0
assert not np.any((w>0)&active)
assert np.all((roof[active]-foot[active]>=1)&(roof[active]-foot[active]<=4))
lab,n=nd.label(active)
assert n==16 and len(paths)==16
used=set()
for row in paths:
 x,y,z=row['entry'];X,Y,Z=row['cave']
 i,j=z+1024,x+1024
 end=Z+1024,X+1024
 assert guard[i,j] and foot[i,j]==y and foot[end]==Y
 assert lab[i,j]==lab[end]!=0 and lab[i,j] not in used
 used.add(lab[i,j])
 seen={(i,j)};q=deque(seen)
 while q:
  a,b=q.popleft()
  for k in [(a+1,b),(a-1,b),(a,b+1),(a,b-1)]:
   if k not in seen and abs(foot[k]-foot[a,b])<=1 and min(roof[k],roof[a,b])-max(foot[k],foot[a,b])>=1:
    seen.add(k);q.append(k)
 assert end in seen
print('OK - 16 disjoint dry approaches with headroom')

def bytes_grid(p,shape):
 with gzip.open(p,'rb') as f:return np.frombuffer(f.read(),'u1').reshape(shape)
res=root/'resources/anel'
from margem import ler,BASE,DEST,FRIOS,NUCLEOS
from banhado57 import check,generate
base56=ler(root/"inputs","plan56")
from picos58 import build,BASE57,results
previous57=generate(base56)
assert np.array_equal(previous57,ler(BASE57,"plan"))
check(base56,previous57)
expected58=build()
from dappled59 import move
assert move(expected58)==json.loads((root/"results/dappled59.json").read_text())
for key,arr in expected58.items():assert np.array_equal(ler(DEST,key),arr)
assert results(expected58)==json.loads((root/"results/picos58.json").read_text())
h57,w57,g57=h,w,plan()[2]
h,w,near=base56.astype("i2")
anterior,agua,borda=ler(BASE,'plan').astype('i2')
assert np.array_equal(agua,w) and np.array_equal(borda,near)
assert np.array_equal(h[w>0],anterior[w>0])
z,x=np.where(h!=anterior)
assert ((x>=1024+196)&(x<=1024+486)&(z>=1024-255)&(z<=1024-130)).all()
assert not np.any((h!=anterior)&active)
assert np.array_equal(h[0:710,:],anterior[:710,:])
for axis in (0,1):
 assert np.abs(np.diff(h.astype(int),axis=axis))[np.diff(h!=anterior,axis=axis)|np.take(h!=anterior,range(2047),axis=axis)].max()<=4
for _,_,_,boxes in planned:
 for a,b,c,d,e,f in boxes:
  if e>=40 and -1024<=a<=d<1024 and -1024<=c<=f<1024:
   idx=np.s_[c+1024:f+1025,a+1024:d+1025]
   assert np.array_equal(h[idx],anterior[idx])
atual=ler(DEST,'quart')
from biomas56 import CAVE, FIXED, fragments
profile=ler(DEST,"cave_profile").reshape(atual.shape)
assert np.array_equal(profile[:25],ler(BASE,'quart')[:25])
locked=np.isin(profile[31],FIXED)
from dappled59 import mask
marsh=(profile[31]==38)&(atual[31]==36)&mask()
assert not (marsh&(w57>0).reshape(512,4,512,4).any(axis=(1,3))).any()
assert not (locked&~marsh&(profile[31]!=atual[31])&~((profile[31]==7)&(atual[31]==49))).any()
for layer,prior in zip(atual,profile):
 assert np.array_equal(layer,np.where(np.isin(prior,CAVE),prior,atual[31]))
assert fragments(atual[31])[0]<fragments(profile[31])[0]
nomes=(res/'names.txt').read_text().splitlines()
neve=np.isin(atual[31],[nomes.index('minecraft:'+n) for n in FRIOS])
massas,total=nd.label(neve)
assert total==4 and len({massas[(z+1024)//4,(x+1024)//4] for x,z in NUCLEOS})==4
def bioma(x,z):
 return nomes[atual[31,(z+1024)//4,(x+1024)//4]]
assert bioma(-560,-500)=='minecraft:snowy_taiga'
assert bioma(-170,-660)==bioma(-350,-460)==bioma(-300,-240)=='minecraft:taiga'
corpos,_=nd.label(w>0,np.ones((3,3)))
interno=corpos==corpos[1024,1224]
assert not interno[0,0] and not interno[1024-201,1024+500]
zona=ler(DEST,'zone')[0]
brejos,_=nd.label((zona==36)&(w==0))
alvo=brejos[1024-192,1024+363]
assert alvo and np.sum((brejos==alvo)&nd.binary_dilation(interno))>=40
assert np.sum((brejos==alvo)&(ler(BASE,'zone')[0]==36))>=500
print('OK - águas e leitos v49, neve nas quatro serras, pântano ligado à margem')
# Reexecuta também os testes históricos no terreno de origem da v49.
h=anterior
old=bytes_grid(root/'inputs/biomes45.gz',(96,512,512))
new=bytes_grid(BASE/'quart.gz',old.shape)
q,j,i=np.nonzero(old!=new)
assert len(q) and q.min()>=0
def local(x,z):
 return ((x>=-605)&(x<25)&(z>=-1024)&(z<-190))|((x>=14)&(x<605)&(z>=180)&(z<855))
assert local(i*4-1024,j*4-1024).all()
names=(res/'names.txt').read_text().splitlines()
deep=(q<18)
assert np.isin(old[q[deep],j[deep],i[deep]],[names.index('minecraft:'+k) for k in ['snowy_beach','frozen_ocean','deep_frozen_ocean']]).all()
skin=bytes_grid(res/'foothills.gz',h.shape)
assert not np.any((skin>0)&((w57>0)|active))
assert set(np.unique(skin))=={0,1,2}
before=bytes_grid(root/'inputs/plan45.gz',(3,2048,2048))
assert (w>=before[1]).all() and (near>=before[2]).all()
river=(w!=before[1])
assert river.sum()>4000 and nd.label(river)[1]==1
assert np.all((h[river]<62)&(w[river]==62))
assert np.all(near[river]==255)
assert np.all((w==before[1])|river)
beach=np.isin(np.load(root/'inputs/relevo.npz')['bm'],[10,14])
change=before[0]!=h
assert not np.any(change & (beach|active|(before[1]>0)))
z,x=np.nonzero(change)
x-=1024;z-=1024
assert np.all((x+173)**2+(z+428)**2>30**2)
assert local(x,z).all()
for _kind,_,_,bb in planned:
 for x0,y0,z0,x1,y1,z1 in bb:
  if y1>=40 and -1024<=x0<=x1<1024 and -1024<=z0<=z1<1024:
   area=np.s_[z0+1024:z1+1025,x0+1024:x1+1025]
   if _kind=='village_snowy':
    assert np.array_equal(h[area],before[0,z0+848:z1+849,x0+1360:x1+1361])
   elif _kind=='igloo' and -300<x0<-270: assert h[area].min()>=85
   elif _kind=='mineshaft_mesa':assert h[area].min()>=y1+4
   else:assert not change[area].any()
for axis in (0,1):
 dif=np.abs(np.diff(h,axis=axis))
 moved=(np.diff(change,axis=axis))|np.take(change,range(2047),axis=axis)
 assert dif[moved].max()<=4
for px,pz in [(-316,-560),(-280,-436)]:
 assert h[1024+pz,1024+px]==before[0,1024+pz,1024+px]
previous=json.loads((root/'inputs/structures45.json').read_text())
assert len(previous)==55 and len(planned)==54
assert h[472,940]==181 and h[255:308,936:993].max()==160
assert {(x,z,len(bb)) for name,x,z,bb in planned if name=='igloo'}=={(-176,-432,1),(-288,-672,8)}
original={(x,z):(kind,x,z,bb) for kind,x,z,bb in previous}
for kind,x,z,bb in planned:
 if kind=='village_snowy':
  assert (x,z)==(-480,-560) and len(bb)==87
  assert np.array_equal(np.array(original[-144,-736][3])+[-336,0,176]*2,np.array(bb))
 elif (x,z)==(-288,-672):
  assert np.array_equal(np.array(original[-560,-512][3])+[272,0,-160]*2,np.array(bb))
 else: assert original[x,z]==(kind,x,z,bb)
assert set((res/'starts.txt').read_text().splitlines())=={f'{x} {z} {n} {len(bb)}' for n,x,z,bb in planned}
assert {p.name for p in res.glob('*.nbt')}=={f'{x}_{z}.nbt' for _,x,z,_ in planned}
print('OK - v49 layout, snowy village, two igloos and 54 records')
