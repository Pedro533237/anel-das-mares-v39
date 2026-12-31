"""Snowy valley and southern mesas. Interventions happen before density compilation."""
from valley import ROOT,save,smooth
import numpy as np,gzip,json
from scipy import ndimage as nd
from scipy.interpolate import PchipInterpolator
# x, z, local half width. Rounded pools at both ends.
RIVER=[(-168,-716,8),(-177,-704,14),(-168,-681,7),(-182,-650,7),
 (-172,-621,6),(-186,-602,8),(-190,-580,6),(-209,-551,7),(-224,-536,7),
 (-237,-519,6),(-253,-514,6),(-270,-503,5),(-283,-494,6),(-298,-491,8)]
# x,z,top elevation and two radii, plateau share
MESAS=[(143,312,129,48,57,.35),(191,465,155,87,83,.44),
 (405,480,164,109,102,.46),(213,661,161,111,107,.53)]
SPURS=[(211,301),(239,305),(278,320),(314,343),(345,363)]
def grid(p,shape):
 return np.frombuffer(gzip.open(ROOT/'resources/anel'/p).read(),'u1').reshape(shape).copy()
def blend_limit(new,old,fixed):
 cross=nd.generate_binary_structure(2,1)
 for _ in range(84):
  new=np.where(fixed,old,np.minimum(new,nd.minimum_filter(new,footprint=cross)+3.3))
 for _ in range(84):
  new=np.where(fixed,old,np.maximum(new,nd.maximum_filter(new,footprint=cross)-3.3))
 return np.rint(new).astype('i2')
def refine(h,bm,water,guard):
 names=(ROOT/'resources/anel/names.txt').read_text().splitlines()
 q=grid('quart.gz',(96,512,512));skin=grid('foothills.gz',h.shape)
 def paint(mask,name):
  full=np.zeros(h.shape,bool);full[sl]=mask
  q[31:,full[2::4,2::4]]=names.index('minecraft:'+name)
 def noise(step,seed):
  arr=np.random.default_rng(seed).standard_normal((int(z.shape[0]/step)+6,int(x.shape[1]/step)+6))
  return nd.map_coordinates(arr,[(z-z.min())/step+2,(x-x.min())/step+2],order=3)
 sl=np.s_[1024-802:1024-377,1024-600:1024-76]
 z,x=np.mgrid[-802:-377,-600:-76]
 base=h[sl].astype('f')
 broad,mid,fine=noise(25,461),noise(10,462),noise(4,463)
 # Reuse exact original ground below all 87 parts rather than flatten the compound.
 oldfoot=np.zeros_like(h,bool)
 for name,cx,cz,boxes in json.loads((ROOT/'inputs/structures46.json').read_text()):
  if name=='village_snowy':
   for x0,_,z0,x1,_,z1 in boxes:oldfoot[z0+1024:z1+1025,x0+1024:x1+1025]=1
 offset=nd.distance_transform_edt(~oldfoot[sl])
 village=smooth((41-offset)/34)*smooth((nd.distance_transform_edt(water[sl]==0)-5)/13)
 village*=smooth((np.hypot(x+555,z+507)-9)/13)
 moved=base.copy()
 area=village>0
 moved[area]=h[z[area]-176+1024,x[area]+336+1024]
 # Avoid copying the old mountain bases beyond the houses.
 moved=np.where(offset<6,moved,np.maximum(70,np.minimum(85,moved)))
 new=base+(moved-base)*village
 paint(village>.62,'snowy_plains')
 # A short spur facing the beach. Keep the igloo and its level shore clear.
 X=x+2*mid+fine;Z=z+2*noise(12,464)+fine
 dist=np.hypot((X+214)/35,(Z+481)/34)
 spur=73+62*np.maximum(0,1-dist**1.23)**1.34+1.7*mid+fine
 protect=smooth((np.hypot(x+173,z+428)-33)/16)*smooth((nd.distance_transform_edt(water[sl]==0)-11)/16)
 new+=np.maximum(0,spur-new)*smooth((1-dist)/.23)*protect
 paint((dist<.89)&(new>90),'grove')
 paint((dist<.89)&(new>106),'snowy_slopes')
 paint((dist<.89)&(new>122),'jagged_peaks')
 # Remove the old village clearing, except for the existing snowy pass to the east.
 north=np.hypot((X+158)/70,(Z+713)/67)
 new+=smooth((1.36-north)/.69)*(74+1.8*broad+mid-new)*protect
 paint((north<1.21)&(x<-92)&(protect>.8),'snowy_taiga')
 # Distance to a meander with continuously varying width, never cut by chunk boundaries.
 a=np.array(RIVER);arc=np.r_[0,np.cumsum(np.hypot(*np.diff(a[:,:2],axis=0).T))]
 d=np.full_like(base,900)
 for u,v,r in PchipInterpolator(arc,a)(np.linspace(0,arc[-1],int(arc[-1]/1.35))):
  j=int(v)+802;i=int(u)+600
  s=np.s_[j-64:j+65,i-64:i+65]
  d[s]=np.minimum(d[s],np.hypot(x[s]+mid[s]*1.5-u,z[s]+fine[s]*.55+mid[s]-v)-r)
 wet=d<=0
 rim=smooth((48-d)/37)
 rim*=smooth((np.hypot(x+350,z+479)-13)/14)
 bed=61.4-np.clip(-d*(.64+.05*mid)+fine*.22,0,7.2)
 ground=62.25+np.maximum(d,0)*(.43+.035*mid)+.13*fine
 new+=rim*(np.where(wet,bed,ground)-new)
 new[~wet & (water[sl]==0)]=np.maximum(new[~wet & (water[sl]==0)],62)
 new[wet]=np.minimum(new[wet],61)
 paint((d<22+2*mid)&(new<83),'taiga')
 paint(d<1.8,'river')
 skin[sl][d<22]=0
 fixed=((np.abs(new-base)<.001)&(d>=43))|(offset<4)|(np.hypot(x+173,z+428)<31)|(np.hypot(x+316,z+560)<8)|(np.hypot(x+280,z+436)<7)
 fixed|=np.hypot(x+341,z+463)<10
 new[fixed]=base[fixed]
 base[offset<4]=moved[offset<4]
 new=blend_limit(new,base,fixed)
 print("wet",new[wet].max(),water[sl][wet].max(),list(zip(x[wet&(new>=62)],z[wet&(new>=62)]))[:7])
 assert not np.any((new[wet]>=62)|(water[sl][wet]>0))
 water[sl][wet]=62
 bm[sl][wet]=20
 guard[sl]=np.maximum(guard[sl],np.rint(255*(1-smooth((nd.distance_transform_edt(~wet)-3)/18))).astype('u1'))
 h[sl]=new
 print('river',wet.sum(),'village',np.sum(oldfoot))
 # Four broad, layered mesas and a separate arc of narrower eroded fins.
 sl=np.s_[1024+185:1024+850,1024+18:1024+600]
 z,x=np.mgrid[185:850,18:600]
 base=h[sl].astype('f')
 broad,mid,fine=noise(24,466),noise(9,467),noise(4,468)
 X=x+6*broad+2.7*mid+.92*fine
 Z=z+6*noise(20,469)+2*noise(9,470)+.75*fine
 red=np.isin(bm[sl],[31,47,51])
 inner=nd.distance_transform_edt(red)
 mask=smooth((inner-5)/22)*smooth((nd.distance_transform_edt(water[sl]==0)-10)/20)
 for ax,az in [(99,621),(117,631),(329,710),(311,710),(475,439),(484,455)]:
  mask*=smooth((np.hypot(x-ax,z-az)-15)/23)
 floor=77+3.7*broad+1.95*mid+.6*fine
 target=floor.copy()
 for cx,cz,top,rx,rz,p in MESAS:
  radius=np.hypot((X-cx+.15*(Z-cz))/rx,(Z-cz)/rz)
  mesa=1-.37*smooth((radius-p+.08)/.24)-.31*smooth((radius-p-.12)/.22)-.32*smooth((radius-p-.28)/.31)
  crown=floor+(top-floor+2.6*broad+1.35*mid+.6*fine)*mesa
  target=np.maximum(target,crown)
 eroded=np.full_like(base,999)
 for (a,b),(c,e) in zip(SPURS,SPURS[1:]):
  t=np.clip(((X-a)*(c-a)+(Z-b)*(e-b))/((a-c)**2+(b-e)**2),0,1)
  eroded=np.minimum(eroded,np.hypot(X-a-t*(c-a),Z-b-t*(e-b)))
 fins=floor.copy()
 rng=np.random.default_rng(46190)
 for u in np.linspace(0,len(SPURS)-1,22):
  a,b=PchipInterpolator(np.arange(len(SPURS)),SPURS)(u)
  a+=rng.normal()*7;b+=rng.normal()*12
  r=np.hypot((X-a)/rng.uniform(7,16),(Z-b)/rng.uniform(9,19))
  fins=np.maximum(fins,floor+rng.uniform(23,64)*(1-smooth((r-.22)/1.04)))
 target=np.maximum(target,fins)
 target+=.6*fine
 new=base+mask*(nd.gaussian_filter(target,.97)-base)
 new=blend_limit(new,base,mask==0)
 h[sl]=new
 cond=red&(mask>.1)
 paint(cond,'badlands')
 paint(cond&(new>122+5*mid)&(broad+.5*mid>.2),'wooded_badlands')
 paint(cond&(eroded<27+2*mid),'eroded_badlands')
 save(ROOT/'resources/anel/quart.gz',q)
 save(ROOT/'resources/anel/foothills.gz',skin)
 print('mesa',new[cond].max(),cond.sum())
