"""Three rocky satellite ridges, preserving the existing floor and the snow belt."""
import numpy as np,gzip
from scipy import ndimage as nd
from pathlib import Path
ROOT=Path(__file__).resolve().parent
# x, z, lateral and longitudinal radii, top elevation, rotation
HILLS=[(-216,-497,19,24,114,.46),(-151,-493,17,22,106,-.59),(-215,-549,15,22,110,-.49)]
def smooth(t):
 t=np.clip(t,0.,1.)
 return t*t*(3-2*t)
def save(path,a):
 with gzip.GzipFile(path,'wb',mtime=0) as f:f.write(a.astype('u1').tobytes())
def sculpt(h,bm,water):
 sl=np.s_[1024-585:1024-457,1024-255:1024-112]
 z,x=np.mgrid[-585:-457,-255:-112]
 base=h[sl].astype('f')
 def noise(n,k):
  return nd.map_coordinates(np.random.default_rng(k).standard_normal((64,64)),[(z+585)/n,(x+255)/n],order=3)
 rough=noise(7,4201);broad=noise(14,4202)
 height=base.copy()
 crown=np.zeros_like(height,dtype=bool)
 shoulder=np.zeros_like(height)
 for i,(a,b,rx,rz,y,rot) in enumerate(HILLS):
  u=x-a+1.45*rough;v=z-b+1.7*broad
  r=np.hypot((u*np.cos(rot)+v*np.sin(rot))/rx,(v*np.cos(rot)-u*np.sin(rot))/rz)
  taper=smooth((1.33-r)/.65)
  ridge=y-25*r-4*r*r+1.4*noise(4,441+i)+1.9*rough
  # Feather the higher hills into the original base. Do not cut down either mountain.
  height+=taper*np.maximum(0,ridge-height)
  crown|=(r<.69+.09*broad)&(base<112)
  shoulder=np.maximum(shoulder,smooth((1.52-r)/.72))
 height+=.62*shoulder*(nd.gaussian_filter(height,1.28)-height)
 height=np.maximum(base,np.rint(height))
 h[sl]=height
 # Local cap biomes allow uncovered summits while the rest of the valley stays snowy.
 crown|=nd.binary_dilation(crown,iterations=2)&(height>=90)&(height<113)
 g=np.hypot(*np.gradient(nd.gaussian_filter(height,1.3)))
 cliff=(.53*rough+.55*noise(10,186)+.58*g+.15*noise(3,442)>.65)
 skin=np.zeros_like(h)
 domain=(shoulder>.18)&(height>=78)&(height<=120)
 skin[sl][domain]=1
 skin[sl][domain&cliff]=2
 save(ROOT/'resources/anel/foothills.gz',skin)
 bm[sl][crown]=5
 assert not np.any(water[sl][domain])
 q=np.frombuffer(gzip.open(ROOT/'inputs/biomes41.gz').read(),'u1').reshape(96,512,512).copy()
 names=(ROOT/'resources/anel/names.txt').read_text().splitlines()
 c=np.zeros_like(h,dtype=bool);c[sl]=crown
 loc=c[2::4,2::4]
 q[35:,loc]=names.index('minecraft:windswept_hills') # only from Y=76
 save(ROOT/'resources/anel/quart.gz',q)
 print('hill caps',int(crown.sum()),'changed terrain',int((height!=base).sum()))
