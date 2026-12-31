"""Locate the highest exposed natural ground in the third peak's neighborhood."""
from common import *
def measure(d,cx,cz):
 a=d.region(cx-20,cz-20,cx+20,cz+20,60,255)
 m=np.isin(d.name,['stone','dirt','grass_block','snow_block','andesite','diorite','granite','gravel','calcite','packed_ice','ice','powder_snow'])[a]
 y,z,x=np.where(m)
 j=int(np.argmax(y))
 return [int(x[j]+cx-20),int(y[j]+60),int(z[j]+cz-20)]
if __name__=='__main__':
 d=World(sys.argv[1])
 a,b,c=[measure(d,*p) for p in ((-314,-558),(-282,-437),(-84,-554))]
 write(sys.argv[2],dict(west=a,southwest=b,east=c),not (150<=c[1]<min(a[1],b[1])))
