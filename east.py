"""One summit behind the foreshore, a snowy ridge by the village and a clean river flank."""
from valley import ROOT,save,smooth
from scipy import ndimage as nd
import numpy as np,gzip
# Single massif with subsidiary shoulders. Values are in global blocks.
RIDGE=[(-85,-555,169,50,66,.18),(-100,-570,146,33,43,.52),(-70,-536,141,34,38,-.33)]
FRONT=-503
def eastern_summit(h,bm,water):
 z,x=np.mgrid[-795:-444,-193:24]
 sl=np.s_[1024-795:1024-444,1024-193:1024+24]
 base=h[sl].astype('f')
 def noise(step,seed):
  ar=np.random.default_rng(seed).normal(size=(int(365/step)+6,int(235/step)+6))
  return nd.map_coordinates(ar,[(z+795)/step+2,(x+193)/step+2],order=3)
 mid=noise(12,4410);fine=noise(5,4411)
 u=x+2.35*mid+.9*fine
 v=z+2.9*noise(15,4412)+noise(5.4,4413)
 body=np.full(base.shape,65.)
 for cx,cz,up,rx,rz,a in RIDGE:
  X=u-cx;Z=v-cz
  r=np.hypot((X*np.cos(a)+Z*np.sin(a))/rx,(Z*np.cos(a)-X*np.sin(a))/rz)
  part=72+(up-72)*np.maximum(0,1-r**1.15)**1.19
  body=np.maximum(body,part)+np.maximum(0,6-abs(part-body))**2/24
 detail=2.05*mid+1.2*fine+.73*noise(3,4414)+3.45*(.65-abs(noise(9,4415)))
 # Feather the new spine down to the existing ridge. Keep all foreground heights.
 weight=smooth((FRONT-z)/16)*smooth((z+621)/19)*smooth((x+138)/11)*smooth((-x-24)/16)
 weight*=smooth((nd.distance_transform_edt(water[sl]==0)-16)/24)
 r=np.maximum(0,body+detail-base)*smooth((body-75)/10)
 raised=base+weight*nd.gaussian_filter(r,1.22)
 cross=nd.generate_binary_structure(2,1)
 for _ in range(16):
  raised=np.maximum(base,np.minimum(raised,nd.minimum_filter(raised,footprint=cross)+3.1))
 height=np.rint(raised).astype('i2')
 h[sl]=height
 def load(name,shape):
  return np.frombuffer(gzip.open(ROOT/'resources/anel'/name).read(),'u1').reshape(shape).copy()
 q=load('quart.gz',(96,512,512));skin=load('foothills.gz',h.shape)
 names=(ROOT/'resources/anel/names.txt').read_text().splitlines()
 def idx(n):return names.index('minecraft:'+n)
 local=q[35][(z+1024)//4,(x+1024)//4]
 rocky=np.isin(local,[idx('windswept_hills'),idx('windswept_forest')])
 cold=np.isin(local,[idx(k) for k in ('snowy_taiga','snowy_slopes','snowy_plains','grove','frozen_peaks','jagged_peaks')])
 dry=nd.distance_transform_edt(water[sl]==0)>8
 # Low pockets left over from the original frozen peak used to snow down by the river.
 east=((x>-141)&(x<3)&(z<-485)&(z>-671)|((x+151)**2+(z+538)**2<14**2))&dry
 south_of_village=z>-634+np.clip((-80-x)*.32,-23,8)+mid*3+fine*1.6
 warm=east&cold&south_of_village
 # Preserve the band of snowy foothills toward the igloo.
 warm&=(x>-111)|(z<-516)
 # The village end of the range has a continuous cold zone, including the saddles.
 north=(~south_of_village)&(x>-136)&(x<4)&(z>-783)&dry&(rocky|((x>-82)&cold))
 # Snow follows elevation and wind on the new peak, clearing its lower shoulders.
 mass=(x>-132)&(x<-24)&(z<-505)&(z>-623)
 cap=mass&(height+mid*2.7+.95*fine>117)
 cap=nd.binary_fill_holes(nd.gaussian_filter(cap.astype('f'),2.9)>.48)
 def paint(mask,name):
  target=np.zeros_like(h,bool);target[sl]=mask
  q[31:,target[2::4,2::4]]=idx(name)
 paint(warm,'taiga')
 # Keep the unsnowed rock on the front spur at the same height.
 paint(((x+100)**2+(z+489)**2<19**2)&(height>104)&rocky,'stony_peaks')
 paint((height>base)&~cap&(height>87),'windswept_hills')
 paint(north&rocky,'snowy_taiga')
 paint(north&(height+1.7*mid>86),'grove')
 paint(north&(height+1.7*mid>98),'snowy_slopes')
 paint(cap,'snowy_slopes')
 paint(cap&(height+mid*2>145),'jagged_peaks')
 save(ROOT/'resources/anel/quart.gz',q)
 g=np.hypot(*np.gradient(nd.gaussian_filter(height.astype('f'),1.5)))
 flank=(height>base)&(height>=84)
 skin[sl][flank]=1
 skin[sl][flank&(g*.87+.38*mid+.27*noise(8,4416)+.12*fine>1.25)]=2
 skin[sl][north|cap|warm]=0
 save(ROOT/'resources/anel/foothills.gz',skin)
 assert not ((height!=base)&(water[sl]>0)).any()
 print('East',int((height!=base).sum()),int(height.max()),'cap',int(cap.sum()),'north',int(north.sum()),'warm',int(warm.sum()))
