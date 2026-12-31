"""Use an existing v45 world dump to independently check surviving cave connections."""
from common import *
from scipy import ndimage as nd
old,new=World(sys.argv[1]),World(sys.argv[2])
mask=np.frombuffer(gzip.open(root/'resources/anel/access.gz').read(),'u1').reshape(3,2048,2048)[0]>0
h,_,_=plan()
results=[]
for i,v in enumerate(json.loads((root/'inputs/entrances.json').read_text()),1):
 x,y,z=v['cave'];r=24
 a,b=slice(z+1024-r,z+1025+r),slice(x+1024-r,x+1025+r)
 j,k=np.ogrid[-r:r+1,-r:r+1]
 dy=np.arange(y-20,y+6)[:,None,None]
 valid=(dy<=h[a,b]-3)&(j*j+k*k<=r*r)
 def clear(w):
  ar=w.cat[w.region(x-r,z-r,x+r,z+r,y-20,y+6)]==0
  return ar[1:]&ar[:-1]&valid
 prior=clear(old);after=clear(new)
 groups,n=nd.label(after)
 home=groups[20,r,r]
 same=(groups==home)&prior&(~mask[a,b]) if home else np.zeros_like(prior)
 common,n=nd.label(same)
 sizes=np.bincount(common.ravel())[1:]
 overlap=int(sizes.max(initial=0))
 results.append(dict(id=i,cave=v['cave'],unchanged_connected=overlap,ok=overlap>=12))
write(sys.argv[3],results,len(results)!=16 or not all(v['ok']for v in results))
