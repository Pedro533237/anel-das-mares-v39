"""Build globally continuous inputs before launching Minecraft. No world writes."""
from pathlib import Path
import json,gzip
import numpy as np
from scipy import ndimage as nd
root=Path(__file__).resolve().parent
data=root/'inputs'
SEA=62
N=2048
h=np.load(data/'relevo.npz')['height'].copy()
assert h.shape==(N,N) and h.min()>0 and h.max()<255
def small(m,area):
    a,n=nd.label(m,np.ones((3,3)))
    return (a!=0)&(np.bincount(a.ravel())[a]<area)
wet=h<SEA
thin=(~wet)&(~nd.binary_opening(~wet,iterations=2))&(h<=63)
wet|=small(~wet,24)|((nd.gaussian_filter(wet.astype('f'),1.8)>.56)&thin)
wet &= ~small(wet,10)
# Slightly reduce shallow water in swamp and mangrove_swamp so they feel more playable and less flooded.
names_path=root/'resources/anel/names.txt'
quart_path=data/'biomes41.gz'
if names_path.exists() and quart_path.exists():
    _names=names_path.read_text().splitlines()
    with gzip.open(quart_path,'rb') as _qf:
        _q=np.frombuffer(_qf.read(),'u1').reshape(96,512,512)
    _hy=np.clip((h[2::4,2::4].astype('i4')+64)//4,0,95)
    _zz,_xx=np.indices((512,512))
    _sb=_q[_hy,_zz,_xx]
    _swamp_ids=[_names.index(b) for b in ('minecraft:swamp','minecraft:mangrove_swamp') if b in _names]
    if _swamp_ids:
        _sm_q=np.isin(_sb,_swamp_ids)
        _sm=np.repeat(np.repeat(_sm_q,4,axis=0),4,axis=1)
        _dry_rng=np.random.default_rng(707)
        _n1=nd.zoom(_dry_rng.normal(size=(N//24+2,N//24+2)).astype('f'),N/(N//24+2),order=3)
        _n2=nd.zoom(_dry_rng.normal(size=(N//10+2,N//10+2)).astype('f'),N/(N//10+2),order=3)
        _raise_field=nd.gaussian_filter(_n1*0.65+_n2*0.35,1.2)
        # Raise shallow swamp/mangrove water (h >= 58) in organic mounds while keeping main channels wet
        _drain=_sm & wet & (h>=58) & (_raise_field>0.02)
        wet &= ~_drain
        h=np.where(_drain,62,h)
# Feed the old pond outlines into the same sea-level shore computation as rivers.
z,x=np.ogrid[-1024:1024,-1024:1024]
lx=(x+310)+2.1*np.sin(.11*z)+1.4*np.sin(.21*z+.1*x)
lz=z-508-.29*(x+310)+2*np.sin(.11*x)+.9*np.sin(.23*x-.14*z)
pond=np.zeros_like(wet)
for i,j,k,l in json.loads((data/'ponds.json').read_text()):
    pond[j+1024,i+1024]=True
pond &= ~small(pond,32)
pond |= np.hypot(lx/33,lz/15)<1
assert nd.label(pond)[1]==4
wet |= pond
dist=nd.distance_transform_edt(pond)
h[pond]=np.rint(62-np.clip(.6+dist[pond]*.48,1,6))
d=nd.distance_transform_edt(wet)
inland=nd.distance_transform_edt(~wet)
def smooth(x):
    t=np.clip(x,0,1)
    return t*t*(3-2*t)
def noise(span,seed):
    n=int(N/span)+2
    out=nd.zoom(np.random.default_rng(seed).normal(size=(n,n)).astype('f'),N/n,order=3)
    assert out.shape==(N,N), (span, out.shape)
    return out
a=noise(23,12); b=noise(8,29)
ref=nd.gaussian_filter(h.astype('f'),1.45)
shallow=np.maximum(62-d*np.clip(.44+.071*a+.04*b,.29,.64)-.42,ref-.34-.1*b)
shallow=np.minimum(shallow,61-np.minimum(d*.25,4)+.28*a)
bed=nd.gaussian_filter(shallow+(ref+.47*a+.26*b-shallow)*smooth((d-4)/24),.84)
bed=np.minimum(61,bed)
bed[d==1]=61
for _ in range(6):bed=np.maximum(bed,nd.maximum_filter(bed,size=3)-1.15)
coast=np.clip(h,62,62+np.rint(inland*.61+.23*a+.42))
h=np.where(wet,np.minimum(61,np.rint(bed)),np.maximum(62,np.rint(coast+(h-coast)*smooth((inland-1)/6)))).astype('i2')
water=np.where(wet,SEA,0).astype('i2')
# Ease the shoulders of the basins over 23 blocks. Preserve the spawn crest.
r=nd.distance_transform_edt(~pond)
s=smooth((r-1)/23)
shelf=np.minimum(h,62+np.maximum(0,(r-1)*.35+.22*a+.12*b))
rim=(~wet)&(r<=24)
h[rim]=np.rint((s*h+(1-s)*shelf)[rim])
bank=nd.maximum_filter(water,size=3)
h[water==0]=np.maximum(h,bank)[water==0]
assert h.min()>=0 and h.max()<=255 and water.min()>=0 and water.max()<=255
assert not ((water>0)&(h>=water)).any()
assert np.all(water[wet]==62) and h[1024,1024]==67
# The shore protection fades continuously, including across chunk boundaries.
guard=np.rint(255*(1-smooth((inland-3)/18))).astype('u1')
from ridges import peaks,mouths
bm=np.load(data/"relevo.npz")["bm"]
h=peaks(h,bm,guard,noise,smooth)
from valley import sculpt
sculpt(h,bm,water)
from serra import region
region(h,bm,water)
from east import eastern_summit
eastern_summit(h,bm,water)
from pass_west import western_pass
western_pass(h,water)
from ranges import refine
refine(h,bm,water,guard)
mouths(h,water)
with gzip.GzipFile(root/'resources/anel/plan.gz','wb',mtime=0) as f:
    for array in [h,water,guard]:f.write(array.astype('u1').tobytes())
print('planned columns',np.unique(water,return_counts=True))

# Classify coast with the design raster, independently of native biome fuzz.
summit=nd.gaussian_filter(nd.maximum_filter(h,size=29).astype('f'),10)
peak=smooth((summit-104)/41)
with gzip.GzipFile(root/'resources/anel/zone.gz','wb',mtime=0) as f:
    for a in [bm,np.rint(peak*255)]:f.write(a.astype('u1').tobytes())

# Apply the two latest stages before compilation. Never open a region file.
from taiga48 import change
from iglu49 import relocate
res=root/'resources'
assets={p.relative_to(res).as_posix():p.read_bytes() for p in (res/'anel').iterdir() if p.is_file()}
change(assets)
relocate(root,assets)
for k,v in assets.items():(res/k).write_bytes(v)

from margem import aplicar
aplicar(res/'anel',res/'anel')
