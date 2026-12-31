"""Control on a separate test world. Never rewrite the template or an existing save."""
from common import *
import shutil,nbtlib,csv
from collections import Counter
if sys.argv[1]=='init':
    for target in sys.argv[2:]:
        shutil.copytree(root/'inputs/empty',target)
        p=Path(target)/'data/minecraft/world_gen_settings.dat'
        data=nbtlib.load(p);data['data']['seed']=nbtlib.Long(26427023);data.save()
else:
    a,b=World(sys.argv[1]),World(sys.argv[2]);blocks=biomes=0;changes=[]
    freq=Counter();underground=0
    with gzip.open(Path(sys.argv[3]).with_suffix('.csv.gz'),'wt') as out:
        csvout=csv.writer(out)
        csvout.writerow(['x','y','z','control','mod'])
        for x in range(-4,4):
            for z in range(-4,4):
                (v,t),(u,s)=a.read(x,z),b.read(x,z)
                mask=v!=u
                blocks+=int(mask.sum());biomes+=int((t!=s).sum())
                underground+=int(np.count_nonzero(((a.cat[v[:110]]==0)!=(b.cat[u[:110]]==0))))
                if np.any(mask) or np.any(t!=s):changes.append([x,z])
                for y,j,i in zip(*np.where(mask)):
                    csvout.writerow([x*16+i,y-64,z*16+j,v[y,j,i],u[y,j,i]])
                freq.update(zip(a.name[v[mask]],b.name[u[mask]]))
    write(sys.argv[3],dict(seed=26427023,checked=64,blocks=blocks,biomes=biomes,air_changes_below_46=underground,frequent=[[p,q,k] for (p,q),k in freq.most_common(6)],chunks=changes),blocks or biomes or a.heights() or b.heights())
