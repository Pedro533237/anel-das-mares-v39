"""Block-level check for a two-block-tall explorer, one-block steps, no mining."""
from common import *
from scipy import ndimage as nd
from collections import deque
def inspect(world,v):
    x,y,z=v['entry'];X,Y,Z=v['cave']
    x0,x1=min(x,X)-12,max(x,X)+12
    z0,z1=min(z,Z)-12,max(z,Z)+12
    y0,y1=Y-10,y+19
    a=world.region(x0,z0,x1,z1,y0,y1)
    clear=(world.cat==0)|np.isin(world.name,['snow','short_grass','tall_grass','fern','large_fern','vine','leaf_litter','pink_petals','dandelion','poppy','grass','small_dripleaf','hanging_roots','glow_lichen','cave_vines','cave_vines_plant','dead_bush','brown_mushroom','red_mushroom','wildflowers','short_dry_grass','tall_dry_grass'])
    air=clear[a];dry=(world.cat[a]==1)&~air&(world.name[a]!='lava')
    head=air&np.roll(air,-1,axis=0)
    head[-1]=False
    steps=head&np.roll(dry,1,axis=0)
    steps[0]=False
    r,c=np.ogrid[z0:z1+1,x0:x1+1]
    dist=np.hypot(c-x,r-z)
    near_end=(c-X)**2+(r-Z)**2<=2
    dy=np.arange(y0,y1+1)[:,None,None]
    # Start on the outdoor side, with at least four blocks of clearance.
    daylight=nd.minimum_filter1d(air.astype('u1'),size=4,axis=0,origin=-2,mode='constant')>0
    front=(c-x)*(X-x)+(r-z)*(Z-z)
    start=steps&daylight&(front<=0)&(dist<=4)&(abs(dy-y)<=3)
    goal=steps&near_end&(abs(dy-Y)<=1)
    queue=deque(map(tuple,np.argwhere(start)))
    parent={p:None for p in queue}
    path=[]
    while queue:
        p=queue.popleft()
        if goal[p]:
            while p is not None:
                j,b,i=p
                path.append([int(i+x0),int(j+y0),int(b+z0)])
                p=parent[p]
            path.reverse();break
        j,b,i=p
        for db,di in [(1,0),(-1,0),(0,1),(0,-1)]:
            if not(0<=b+db<a.shape[1] and 0<=i+di<a.shape[2]):continue
            for dj in [0,1,-1]:
                q=(j+dj,b+db,i+di)
                if not steps[q] or q in parent:continue
                if dj==1 and not air[j+2,b,i]:continue
                if dj==-1 and not air[j+1,b+db,i+di]:continue
                parent[q]=p;queue.append(q)
    lab,n=nd.label(head&(dy<=Y+5)&(np.hypot(c-X,r-Z)<=10))
    cave=lab[Y-y0,Z-z0,X-x0]
    vol=int(np.sum(lab==cave)) if cave else 0
    # Look past the custom throat for a continuing native cavity.
    remote=int(((lab==cave)&(np.hypot(c-X,r-Z)>=5)&(front>=(X-x)**2+(Z-z)**2-15)).sum()) if cave else 0
    return dict(**v,walk=path,volume=vol,beyond=remote,ok=bool(path and vol>=36 and remote>=3))
if __name__=='__main__':
    w=World(sys.argv[1])
    rows=[inspect(w,v)for v in json.loads((root/'inputs/entrances.json').read_text())]
    write(sys.argv[2],rows,len(rows)!=16 or not all(r['ok'] for r in rows))
