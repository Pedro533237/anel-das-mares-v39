"""Local high western spur, low eastern ridge and a temperate saddle. All coordinates global."""
import numpy as np, gzip,json
from scipy import ndimage as nd
from valley import ROOT,save,smooth
# (x, z, summit, width, length, rotation). Heights are before erosion and rock noise.
WEST=[(-304,-457,159,51,64,.53),(-282,-431,190,57,76,.42),(-265,-414,163,41,59,.27),
      (-294,-406,160,48,45,.6),(-258,-449,149,40,58,.56),(-306,-438,157,52,38,.14)]
EAST=[(-154,-488,103,36,33,.53),(-116,-457,108,36,44,-.32),(-99,-483,120,42,42,-.22),
      (-124,-515,113,41,42,-.49),(-90,-522,130,53,52,.32),(-78,-552,118,46,58,.4),
      (-111,-568,123,50,56,-.2),(-93,-602,132,49,46,.33),(-100,-632,113,47,47,.28),
      (-73,-657,114,40,46,.68),(-50,-686,109,35,38,.23),(-36,-710,101,33,40,.28),
      (-32,-739,96,28,34,.16)]
VALLEY=[(-244,-514,15),(-221,-529,29),(-198,-553,34),(-184,-584,36),(-168,-617,36),(-159,-633,23)]
def region(h,bm,water):
 sl=np.s_[1024-810:1024-300,1024-405:1024+64]
 z,x=np.mgrid[-810:-300,-405:64]
 base=h[sl].astype('f')
 def noise(k,n):
  grid=np.random.default_rng(k).standard_normal((int(530/n)+6,int(500/n)+6))
  return nd.map_coordinates(grid,[(z+810)/n+2,(x+405)/n+2],order=3).astype('f')
 broad=noise(430,24);mid=noise(431,12);fine=noise(432,5.2);micro=noise(433,2.9)
 X=x+3.6*broad+1.8*mid+.75*fine
 Z=z+3.7*noise(434,23)+1.85*noise(435,10)+.7*noise(436,5)
 # Protect shoreline, igloo, village, ruins and the full approaches to existing caves.
 safe=smooth((nd.distance_transform_edt(water[sl]==0)-13)/22)
 safe*=smooth((np.hypot(x+173,z+428)-31)/20)
 safe*=smooth((nd.distance_transform_edt(~np.isin(bm[sl],[10,14]))-3)/19)
 for _,ax,az,boxes in json.loads((ROOT/'inputs/structures45.json').read_text()):
  if not (-500<ax<100 and -870<az<-270):continue
  for x0,y0,z0,x1,y1,z1 in boxes:
   if y1<40:continue
   sx=slice(max(0,z0+810-33),max(0,z1+810+34));sy=slice(max(0,x0+405-33),max(0,x1+405+34))
   a=x[sx,sy];b=z[sx,sy]
   safe[sx,sy]*=smooth((np.hypot(np.maximum(0,np.maximum(x0-a,a-x1)),np.maximum(0,np.maximum(z0-b,b-z1)))-9)/21)
 for path in json.loads((ROOT/'inputs/entrances.json').read_text()):
  for u,y,v in (path['entry'],path['cave']):
   if -450<u<105 and -860<v<-260:safe*=smooth((np.hypot(x-u,z-v)-13)/21)
 # Distance to variable-width, curved valley centerline.
 d=np.full(x.shape,999.)
 for (a,b,r),(c,e,s) in zip(VALLEY,VALLEY[1:]):
  t=np.clip(((X-a)*(c-a)+(Z-b)*(e-b))/((c-a)**2+(e-b)**2),0,1)
  d=np.minimum(d,np.hypot(X-a-(c-a)*t,Z-b-(e-b)*t)-r-t*(s-r))
 valley=smooth((31-d)/36)
 floor=73.8+1.7*broad+1.25*mid+.45*fine+.13*micro+np.maximum(0,d+14)*.17
 def ridges(points,foot):
  result=np.full(base.shape,50.)
  reach=np.zeros_like(result)
  for a,b,y,rx,rz,angle in points:
   u,v=X-a,Z-b
   r=np.hypot((u*np.cos(angle)+v*np.sin(angle))/rx,(v*np.cos(angle)-u*np.sin(angle))/rz)
   # Broken convex rock faces meet in shallow saddles rather than straight cones.
   part=foot+(y-foot)*np.maximum(0,1-r**1.18)**1.26
   result=np.maximum(result,part)+np.maximum(0,6-abs(result-part))**2/24
   reach=np.maximum(reach,smooth((1.26-r)/.6))
  return result,reach
 west,sw=ridges(WEST,76)
 east,se=ridges(EAST,69)
 erosion=2.6*mid+1.5*fine+.65*micro+4.1*(.62-np.abs(noise(437,10)))
 west+=erosion*1.53
 east+=erosion
 # Lower the old eastern wall fully, including its flanks behind the new crest.
 old=smooth((X+194)/44)*smooth((-Z-472)/48)*smooth((Z+673)/35)*smooth((20-X)/48)
 eastfield=np.maximum(se,old)
 eastbase=np.maximum(76+mid*2+1.25*fine+broad*3,east)
 height=base+sw*np.maximum(0,west-base)
 height+=eastfield*(eastbase-height)
 height+=valley*(floor-height)
 height=nd.gaussian_filter(height,1.08)
 amp=np.maximum.reduce([sw,eastfield,valley])
 height=base+safe*np.minimum(1,amp*4)*(height-base)
 # Bound local gradients near the old cliffs without cutting the protected footprint.
 active=(safe>0)&(amp>0)
 cross=nd.generate_binary_structure(2,1)
 limit=np.clip(2.92+.31*fine+.28*mid,2.3,3.38)
 for _ in range(65):
  lo=nd.minimum_filter(height,footprint=cross)
  height=np.where(active,np.minimum(height,lo+limit),height)
 for _ in range(65):
  hi=nd.maximum_filter(height,footprint=cross)
  height=np.where(active,np.maximum(height,hi-limit),height)
 height+=np.minimum(1,amp*6)*safe*.58*(nd.gaussian_filter(height,1.45)-height)
 height=np.rint(height).astype('i2')
 h[sl]=height
 # Small changes of climate across the tree line. Do not touch the deep biomes.
 q=np.frombuffer(gzip.open(ROOT/'resources/anel/quart.gz').read(),'u1').reshape(96,512,512).copy()
 names=(ROOT/'resources/anel/names.txt').read_text().splitlines()
 def paint(mask,name):
  loc=np.zeros_like(h,bool);loc[sl]=mask
  q[31:,loc[2::4,2::4]]=names.index('minecraft:'+name)
 cold=(sw>.25)&(safe>.5)&(height>91)
 paint(cold,'grove')
 paint(cold&(height+mid*4>113),'snowy_slopes')
 paint(cold&(height+mid*4>143),'jagged_peaks')
 hills=(eastfield>.19)&(safe>.52)&(height>75)
 paint(hills,'windswept_forest')
 paint(hills&(height+mid*4>92),'windswept_hills')
 forest=(d<3.5+1.4*fine)&(height<91)&(safe>.78)
 paint(forest,'taiga')
 save(ROOT/'resources/anel/quart.gz',q)
 skin=np.frombuffer(gzip.open(ROOT/'resources/anel/foothills.gz').read(),'u1').reshape(h.shape).copy()
 slope=np.hypot(*np.gradient(nd.gaussian_filter(height.astype('f'),1.55)))
 stone=(slope*.87+.44*mid+.31*noise(438,8)+.16*fine>1.18)
 skin[sl][(amp>.1)&(safe>.1)]=0
 skin[sl][hills&(height>=82)]=1
 skin[sl][hills&(height>=82)&stone]=2
 skin[sl][forest]=0
 save(ROOT/'resources/anel/foothills.gz',skin)
 bm[sl][hills]=5
 assert np.all(height[water[sl]>0]==base[water[sl]>0])
 print('regional changes',int((height!=base).sum()),'taiga',forest.sum(),'west',height[cold].max(),'east',height[hills].max(),'green',np.percentile(height[forest],[0,50,100]))
