from surface import inspect
import numpy as np
from common import *
from scipy import ndimage as nd
h,w,_=plan()
assert h.shape==(2048,2048) and np.all(w[h<62]==62)
assert np.array_equal(np.unique(w),[0,62])
assert np.all(h[w>0]<w[w>0])
assert len(set((x,z) for _,x,z,b in planned))==len(planned)==55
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
print('OK - 55 starts, sea level, wet edges and synthetic defects')
