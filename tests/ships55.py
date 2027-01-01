from common import *
from structures import material
d=World(sys.argv[1])
check=np.array([material('shipwreck',n) for n in d.name])
count=fail=0
for kind,x,z,boxes in planned:
    if kind!='shipwreck' or max(abs(x),abs(z))<1024:continue
    a,_,c,e,_,g=boxes[0]
    v=d.region(a,c,e,g,0,150)
    wood=check[v]
    yy=np.nonzero(wood)[0]
    count+=1
    if not len(yy):
        print(x,z,'missing'); fail+=1;continue
    low=int(yy.min());high=int(yy.max())
    floor=wood.argmax(axis=0)
    zz,xx=np.where(wood.any(axis=0))
    support=any(((d.cat[v[np.maximum(0,floor[zz,xx]-k),zz,xx]]==1)&(floor[zz,xx]>=k)).any() for k in range(1,5))
    print(x,z,'Y',low,high,'hull',len(yy),'support',support)
    fail+=not support or np.median(yy)>62
sys.exit(int(count!=11 or fail>0))
