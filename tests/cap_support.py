"""Additional check for natural red mushroom caps. Does not override the six-face test."""
from common import *
from scipy import ndimage as nd
d=World(sys.argv[1])
report=json.loads(Path(sys.argv[2]).read_text())
count,materials,points=report['floating']
verified=set();roots=set()
for x,z in points:
    x0,x1=max(-1024,x-14),min(1023,x+14)
    z0,z1=max(-1024,z-14),min(1023,z+14)
    data=d.region(x0,z0,x1,z1,62,125)
    a=d.name[data]
    m=np.isin(a,['red_mushroom_block','mushroom_stem'])
    groups,n=nd.label(m,nd.generate_binary_structure(3,2))
    solid=d.cat[data]!=0
    full,k=nd.label(solid)
    supported=np.isin(full,np.unique(full[0]))
    bm=np.load(root/'inputs/relevo.npz')['bm'][z0+1024:z1+1025,x0+1024:x1+1025]
    wet=plan()[1][z0+1024:z1+1025,x0+1024:x1+1025]>0
    ocean=wet&np.isin(bm,[12,23,24,25,26,27,28,37,38])
    caps=(a=='red_mushroom_block')&(~supported)&ocean[None]
    for group in np.unique(groups[caps]):
        root_cells=np.argwhere((groups[1:]==group)&(a[1:]=='mushroom_stem')&np.isin(a[:-1],['grass_block','dirt','podzol','mycelium'])&supported[:-1])
        if root_cells.size==0:continue
        roots.update((int(i+x0),int(y+63),int(j+z0))for y,j,i in root_cells)
        verified.update((int(i+x0),int(y+62),int(j+z0))for y,j,i in np.argwhere((groups==group)&caps))
write(sys.argv[3],dict(flagged=count,grounded_stems=sorted(roots),cap_blocks_connected_by_edges=sorted(verified)),len(verified)!=count or count!=materials.get('red_mushroom_block',0))
