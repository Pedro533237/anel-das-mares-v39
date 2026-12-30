"""Coordinates & actual surface states for diagnostics from surface.py."""
from common import *
import csv
from collections import Counter
world=World(sys.argv[1])
h,w,guard=plan()
issues=np.load(world.d/'issues.npz')
indices=['dry','spill','bed_air','flow','unfilled_surface','seam']
mask=np.logical_or.reduce([issues[k] for k in indices])
s=Counter()
with Path(sys.argv[2]).open('w') as file:
    wr=csv.writer(file)
    wr.writerow(['x','z','bed','target','state_at_62','state_at_63','air_y','checks'])
    for j,i in zip(*np.where(mask)):
        x,z=int(i)-1024,int(j)-1024
        a=world.read(x//16,z//16)[0][:,z%16,x%16]
        ys=64+np.arange(h[j,i],w[j,i]+1)
        air=[str(k-64) for k in ys if world.cat[a[k]]==0]
        block=world.name[a[126]]
        wr.writerow([x,z,h[j,i],w[j,i],block,world.name[a[127]],' '.join(air),' '.join(k for k in indices if issues[k][j,i])])
        if issues['unfilled_surface'][j,i]:s[block]+=1
print('Y62',s)
