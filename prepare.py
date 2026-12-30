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
with gzip.GzipFile(root/'resources/anel/plan.gz','wb',mtime=0) as f:
    for array in [h,water,guard]:f.write(array.astype('u1').tobytes())
print('planned columns',np.unique(water,return_counts=True))
