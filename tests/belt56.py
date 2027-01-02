"""Read per-height counts for every column in the exterior belt at TERRAIN."""
from common import *
def read(paths):
 d={}
 for p in paths:
  for row in (Path(p)/'starts.tsv').read_text().splitlines():
   if not row.startswith('PROFILE '):continue
   x,z,cols,*counts=map(int,row.split()[1:])
   assert len(counts)==100
   assert cols==sum(max(abs(i),abs(j))<=2040 for i in range(x*16,x*16+16) for j in range(z*16,z*16+16))
   assert (x,z) not in d
   d[x,z]=[cols]+counts
 assert set(d)=={(x,z) for x in range(-128,128) for z in range(-128,128) if not(-64<=x<64 and -64<=z<64)}
 s=np.sum(list(d.values()),axis=0)
 assert s[0]==4081**2-2048**2
 return dict(chunks=len(d),columns=int(s[0]),air=s[1:].tolist(),low=-54,high=45,air_fraction=float(s[1:].mean()/s[0]),air_below_zero=float(s[1:55].mean()/s[0]))
if __name__=='__main__':
 v=read(sys.argv[3:]);a=read([sys.argv[2]])
 mae=float(np.abs(np.subtract(a['air'],v['air'])).mean()/v['columns'])
 write(sys.argv[1],dict(stage="TERRAIN",vanilla=v,custom=a,profile_mae=mae),mae>.025)
