from common import *
from collections import Counter
a,b=World(sys.argv[1]),World(sys.argv[2])
out=Path(sys.argv[3])
count=delta=0
pairs=Counter()
assert (a.d/'states.txt').read_bytes()==(b.d/'states.txt').read_bytes()
for i in range(-8,8):
    for j in range(-8,8):
        x,y=[w.read(i,j)[0] for w in (a,b)]
        mask=(x!=y)
        if mask.any():
            count+=1
            delta+=int(mask.sum())
            pairs.update(zip(a.name[x[mask]],a.name[y[mask]]))
write(out,dict(chunks=256,different=count,states=delta,frequent=[[u,v,n] for (u,v),n in pairs.most_common(12)]),delta)
