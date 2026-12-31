"""Compile the local v48 change from the unmodified v46 mod JAR."""
import sys,gzip,json,zipfile
import numpy as np
from scipy import ndimage as nd

GAIN=14
# Outline traced on the supplied north projection. The southern edge fades beyond the crop.
original=[(44,957),(79,932),(96,902),(154,910),(220,877),(265,845),(306,839),
 (332,815),(410,770),(419,751),(420,708),(444,669),(430,650),(429,634),
 (364,620),(340,591),(381,568),(438,506),(473,495),(497,496),(522,469),
 (566,482),(619,488),(636,550),(606,613),(590,658),(560,682),(522,751),
 (476,806),(427,825),(384,861),(313,884),(224,949),(238,982),(269,1008),
 (328,1002),(361,1014),(410,1053),(518,1044),(554,1099),(488,1121),
 (320,1135),(244,1108),(224,1055),(182,1048),(177,1079),(123,1074),
 (83,1032),(106,1004),(71,969)]
# Narrow opening on the north coast, and the forest around the river source.
outline=[(-188,-846),(-184,-805),(-191,-755),(-228,-728),(-288,-706),
 (-282,-685),(-230,-674),(-212,-640),(-194,-640),(-192,-607),
 (-139,-593),(-106,-609),(-96,-632),(-86,-680),(-90,-717),
 (-108,-749),(-101,-794),(-112,-856)]
def ease(t):
 t=t.clip(0,1)
 return t*t*(3-2*t)
def change(res):
 def load(n,shape):
  return np.frombuffer(gzip.decompress(res['anel/'+n+'.gz']),'u1').reshape(shape).copy()
 def put(n,a):res['anel/'+n+'.gz']=gzip.compress(a.tobytes(),compresslevel=6,mtime=0)
 plan=load('plan',(3,2048,2048));zone=load('zone',(2,2048,2048))
 q=load('quart',(96,512,512));skin=load('foothills',(2048,2048))
 names=res['anel/names.txt'].decode().splitlines()
 def idx(n):return names.index('minecraft:'+n)
 sl=np.s_[1024-856:1024-196,1024-600:1024+40]
 z,x=np.mgrid[-856:-196,-600:40]
 h=plan[0][sl];old=h.astype(float);wet=plan[1][sl]>0
 u,v=x,z
 a=np.zeros_like(h,bool)
 for (i,j),(k,l) in zip(outline,outline[1:]+outline[:1]):
  if j!=l:a^=((v>j)!=(v>l))&(u<i+(v-j)*(k-i)/(l-j))
 signed=nd.distance_transform_edt(a)-nd.distance_transform_edt(~a)
 rng=np.random.default_rng(26427022)
 def noise(r):
  b=nd.gaussian_filter(rng.normal(size=a.shape),r)
  return b/b.std()
 edge=nd.gaussian_filter(signed,5)+2.5*noise(10)+.95*noise(4)
 access=load('access',(3,2048,2048))[0][sl]>0
 dry=~wet&~np.isin(zone[0][sl],[10,14])
 # Preserve v47 south of the marked area, including the original river valley.
 # Invert the camera inclination. The river itself remains in the river biome.
 u=(x+291)*691/560+345.5
 v=(z+555+.04*(319-old))*691/560.45+750.5
 a=np.zeros_like(h,bool)
 for (i,j),(k,l) in zip(original,original[1:]+outline[:1]):
  if j!=l:a^=((v>j)!=(v>l))&(u<i+(v-j)*(k-i)/(l-j))
 signed=nd.distance_transform_edt(a)-nd.distance_transform_edt(~a)
 rng47=np.random.default_rng(26427022)
 def noise47(r):
  b=nd.gaussian_filter(rng47.normal(size=a.shape),r)
  return b/b.std()
 original_edge=nd.gaussian_filter(signed,5)+2.5*noise47(10)+.95*noise47(4)
 # Enlarge the eastern summit and its shoulders, preserving the low coastal spurs.
 r=np.hypot((x+84)/52,(z+552)/63)
 boost=GAIN*ease((1-r)/.93)*ease((old-82)/28)*ease((nd.distance_transform_edt(dry)-8)/14)
 boost*=ease((nd.distance_transform_edt(~access)-4)/8)
 boost*=ease((-503-z)/12)
 new=old+boost
 for _ in range(12):new=np.maximum(old,np.minimum(new,nd.minimum_filter(new,footprint=nd.generate_binary_structure(2,1))+3.5))
 h[:]=np.rint(new)
 assert not ((old!=h)&(~dry|access)).any() and 179<=h[304,516]<=182
 def paint(m,n):
  qq=q[:,42:207,106:266]
  qq[31:,m[2::4,2::4]]=idx(n)
 hills=(r<1)&(z<-503)&dry
 cap=hills&(h>110+noise47(8)*2.2)
 paint(cap,'snowy_slopes');paint(cap&(h>145),'jagged_peaks')
 forest=(original_edge>-3)&dry&~cap
 # Keep the central water cells unchanged, even on small bends in the stream.
 watercell=wet.reshape(165,4,160,4).sum(axis=(1,3))>=8
 forest&=~watercell.repeat(4,0).repeat(4,1)
 paint(forest,'taiga')
 skin[sl][forest|cap]=0
 old=h.astype(float)
 # Snow mountain with two offset shoulders. Leave the cave approach in its original saddle.
 def paint(m,n):
  q[31:,42:207,106:266][:,m[2::4,2::4]]=idx(n)
 mid=noise(9);fine=noise(3)
 X=x+mid*2.4+fine;Z=z+2.8*noise(12)+fine
 dist=np.hypot((X+57)/43,(Z+744)/64)
 target=old.copy()
 for cx,cz,hi,rx,rz in [(-58,-744,157,42,59),(-72,-759,137,32,38),(-50,-714,134,30,42)]:
  rad=np.hypot((X-cx+.13*(Z-cz))/rx,(Z-cz)/rz)
  target=np.maximum(target,77+(hi-77)*np.maximum(0,1-rad**1.18)**1.24+mid*2+fine)
 fac=ease((1.24-dist)/.37)*ease((nd.distance_transform_edt(~access)-5)/14)*ease((nd.distance_transform_edt(dry)-5)/13)
 new=old+nd.gaussian_filter(target-old,1.12)*fac
 for _ in range(18):new=np.maximum(old,np.minimum(new,nd.minimum_filter(new,footprint=nd.generate_binary_structure(2,1))+3.1))
 h[:]=np.rint(new)
 assert not ((old!=h)&(~dry|access)).any()
 # Replace the previous northern extension. Retain existing river cells.
 south=-643+5*mid+8*np.sin(x/22)
 trim=dry&(x>-365)&(x<0)&(z<south)&(edge<=0)
 paint(trim,'snowy_taiga')
 paint(trim&(h>90+mid*3),'grove')
 paint(trim&(h>110+mid*2),'snowy_slopes')
 paint(trim&(h>136+mid*2),'jagged_peaks')
 forest=(edge>0)&dry&(z<-615)&(dist>0.81)
 forest&=~(wet.reshape(165,4,160,4).sum(axis=(1,3))>=8).repeat(4,0).repeat(4,1)
 paint(forest,'taiga')
 skin[sl][trim|forest]=0
 print('peak',h[dist<1].max())
 # The open-water sector is slightly wider than the sandy beach.
 sl2=np.s_[:368,632:1048]
 zz,xx=np.mgrid[-1024:-656,-392:24]
 land=plan[1][sl2]==0
 kind=zone[0][sl2]
 sea=(~land)&np.isin(kind,[12,23,24,25,37,38])
 dist=nd.distance_transform_edt(~sea)
 wave=5*np.sin((zz+xx*.19)/26)+2.6*np.sin((zz-xx*.13)/11)
 extent=47+15*ease((-zz-820)/70)
 sector=(abs(xx+147+.62*wave)<extent)&(zz<-762+3*np.sin(xx/16))
 coast=sector&land
 sand=coast&((kind==10)|((dist<10+2.8*np.cos(xx/11))&(plan[0][sl2]<73)))
 deep=sea&np.isin(kind,[23,24,38])
 kind[coast]=1
 kind[sand]=14
 kind[sector&sea]=12
 kind[sector&deep]=23
 skin[sl2][coast]=0
 def north(mask,name,start=31):
  q[start:,:92,158:262][:,mask[2::4,2::4]]=idx(name)
 coldshore=land&~sector&(dist<14)&(kind==10)
 north(coldshore,'snowy_beach')
 north(coast,'taiga')
 north(sand,'beach')
 north(sector&sea,'ocean',18)
 north(sector&deep,'deep_ocean',18)
 # Thaw the shoreline where the southern taiga meets the bay, leaving the igloo inlet cold.
 b=zone[0][sl]
 lower=(z>-316+5*mid)&(z<-245)&(x>-221)&(x<-97)
 margin=lower&~wet&((b==10)|((nd.distance_transform_edt(~wet)<7)&(old<70)))
 b[margin]=14
 b[lower&wet&(b==11)]=12
 paint(margin,'beach')
 paint(lower&wet,'ocean')
 paint(lower&~wet&~margin&(old<89),'taiga')
 # Close small warm gaps surrounded by snowy slopes, without changing beaches or water.
 local=q[36,42:207,106:266]
 cold=np.isin(local,[idx(n) for n in ['snowy_slopes','grove','snowy_taiga','jagged_peaks','snowy_plains','frozen_peaks']])
 holes=nd.binary_fill_holes(cold)&~cold
 labels,num=nd.label(holes)
 small=holes&(np.bincount(labels.ravel())[labels]<32)
 fix=small.repeat(4,0).repeat(4,1)&dry&~forest&~lower
 paint(fix,'grove')
 skin[sl][fix]=0
 # A frozen biome anywhere in the feature search can seed an iceberg.
 # Remap only marine cells in the lower layers, retaining cave biomes.
 col=q[:,:92,158:262]
 for src,dst in [('snowy_beach','beach'),('frozen_ocean','ocean'),('deep_frozen_ocean','deep_ocean')]:
  col[(col==idx(src))&sector[None,2::4,2::4]]=idx(dst)
 print('sand',sand.sum(),'sea',(sea&sector).sum())
 y=nd.gaussian_filter(nd.maximum_filter(plan[0].astype('f'),size=29),10)
 zone[1]=np.rint(ease((y-104)/41)*255)
 print('forest',forest.sum(),'warm gaps',fix.sum())
 for n,b in [('quart',q),('zone',zone),('plan',plan),('foothills',skin)]:put(n,b)
if __name__=='__main__':
 with zipfile.ZipFile(sys.argv[1]) as inp:res={n:inp.read(n) for n in inp.namelist() if not n.endswith('/')}
 meta=json.loads(res['fabric.mod.json'])
 assert meta['version']=='46.0.0'
 meta['version']='48.0.0';res['fabric.mod.json']=json.dumps(meta).encode()
 change(res)
 with zipfile.ZipFile(sys.argv[2],'w',zipfile.ZIP_DEFLATED) as f:
  for n,b in res.items():f.writestr(n,b)
