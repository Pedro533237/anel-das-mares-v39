"""Open a snow-covered pass between the two existing western summits."""
from valley import ROOT,save,smooth
from scipy.interpolate import PchipInterpolator
from scipy import ndimage as nd
import numpy as np, gzip
# x, z, floor, half width. Pass north of the existing entrance and descend
# to meet the lower green valley. No writes to finished terrain.
PATH=[(-466,-467,81,11),(-425,-477,84,15),(-397,-491,89,12),
      (-352,-509,96,13),(-335,-508,95,14),(-300,-495,89,12),
      (-273,-492,83,16),(-248,-502,77,12),(-222,-509,75,8)]
MAX_STEP=3.2
def western_pass(h,water):
 zs,xs=-580,-480
 sl=np.s_[zs+1024:1024-396,xs+1024:1024-205]
 z,x=np.mgrid[zs:-396,xs:-205]
 orig=h[sl].astype('f')
 def noise(k,step):
  a=np.random.default_rng(k).standard_normal((80,105))
  return nd.map_coordinates(a,[(z-zs)/step+2,(x-xs)/step+2],order=3)
 broad,mid,fine=noise(4501,22),noise(4502,9),noise(4503,4)
 axis,level,radius=PchipInterpolator(np.array(PATH)[:,0],np.array(PATH)[:,1:])(x).transpose(2,0,1)
 side=z-axis+1.5*mid+.7*fine+1.6*broad
 dist=np.abs(side)
 shoulder=np.maximum(0,dist-radius+1.3*mid)
 flank=smooth(shoulder/18)
 grade=2.8+.15*noise(4504,18)
 floor=level+1.15*broad+.57*mid+.26*fine+.022*dist
 walls=grade*(shoulder-8*(1-np.exp(-shoulder/8)))
 walls+=flank*(3*mid+1.5*fine+2.2*noise(4505,13))
 cut=floor+walls
 # Soft minimum at the old hillsides. Keep the high points, cave access
 # (including buried end at -350,-479) and nearby coastal heights intact.
 depth=np.maximum(0,orig-cut)+np.maximum(0,6-np.abs(orig-cut))**2/24
 weight=smooth((x+466)/30)*smooth((-223-x)/27)*smooth((z+568)/16)*smooth((-409-z)/27)
 for a,b,inner,outer in [(-316,-560,8,24),(-280,-436,8,22),(-350,-479,7,21),(-341,-463,9,22)]:
  weight*=smooth((np.hypot(x-a,z-b)-inner)/(outer-inner))
 new=orig-weight*nd.gaussian_filter(depth,1.16)
 cross=nd.generate_binary_structure(2,1)
 for _ in range(52):
  new=np.minimum(orig,np.maximum(new,nd.maximum_filter(new,footprint=cross)-MAX_STEP))
 height=np.rint(new).astype('i2')
 assert not ((height!=orig)&(water[sl]>0)).any()
 h[sl]=height
 names=(ROOT/'resources/anel/names.txt').read_text().splitlines()
 file=ROOT/'resources/anel/quart.gz'
 q=np.frombuffer(gzip.open(file).read(),'u1').reshape(96,512,512).copy()
 def paint(mask,biome):
  full=np.zeros_like(h,bool);full[sl]=mask
  q[31:,full[2::4,2::4]]=names.index('minecraft:'+biome)
 region=(weight>.3)&(dist<radius+26+mid)&(x<-245+3*broad)
 line=height+mid*2.4+fine
 paint(region&(line<121),'grove')
 paint(region&(line<104)&(dist<radius+4+broad),'snowy_taiga')
 save(file,q)
 print('Pass',np.count_nonzero(height!=orig),'min/max',height[height!=orig].min(),height[height!=orig].max())
