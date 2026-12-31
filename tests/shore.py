"""Compare the igloo and frozen shoreline with an existing v45 dump of the same order."""
from common import *
a,b=map(World,sys.argv[1:3])
assert (a.d/'states.txt').read_bytes()==(b.d/'states.txt').read_bytes()
x0,z0=-235,-459
x1,z1=-89,-321
z,x=np.mgrid[z0:z1+1,x0:x1+1]
ig=(x>=-176)&(x<=-170)&(z>=-432)&(z<=-425)
near=(x+173)**2+(z+428)**2<=30**2
shore=np.load(root/'inputs/relevo.npz')['bm'][z+1024,x+1024]==10
water=plan()[1][z+1024,x+1024]>0
old,new=[d.region(x0,z0,x1,z1,60,86) for d in (a,b)]
ice=np.isin(a.name,['ice','packed_ice','blue_ice','frosted_ice'])
delta=old!=new
r=dict(igloo_changed=int(delta[:,ig].sum()),radius30_changed=int(delta[:,near].sum()),snowy_beach_columns=int(shore.sum()),snowy_beach_changes=int(delta[:,shore].sum()),coastal_ice_changed=int((ice[old[2,water]]!=ice[new[2,water]]).sum()),ice_surface=int(ice[new[2,water]].sum()))
from collections import Counter
changes=delta&near[None]
r["changed_materials"]=dict(Counter(str(a.name[i])+" to "+str(b.name[j]) for i,j in zip(old[changes],new[changes])))
r["highest_change_y"]=int(np.nonzero(changes)[0].max(initial=-1)+60) if changes.any() else None
r['beach_delta']=[dict(x=int(x0+i),y=int(60+j),z=int(z0+k),old=a.name[old[j,k,i]],new=b.name[new[j,k,i]]) for j,k,i in zip(*np.where(delta&shore[None]))]
# Decoration may move, but the beach material and support must stay in place.
allowed={'air','snow','spruce_leaves','short_grass','fern'}
r['beach_terrain_changed']=sum(v['old']!=v['new'] and not {v['old'],v['new']}<=allowed for v in r['beach_delta'])
write(sys.argv[3],r,r['igloo_changed'] or r['coastal_ice_changed'] or r['ice_surface']==0 or r['beach_terrain_changed'])
