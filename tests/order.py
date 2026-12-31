"""Strict comparison. No whitelist, including plants and block properties."""
from common import *
import csv
def compare(one,two,out):
    a,b=World(one),World(two)
    out=Path(out)
    if (a.d/'states.txt').read_bytes()!=(b.d/'states.txt').read_bytes() or (a.d/'biomes.txt').read_bytes()!=(b.d/'biomes.txt').read_bytes():
        raise ValueError('incompatible state or biome registries')
    ids={name:int(i) for i,name in map(str.split,(a.d/'biomes.txt').read_text().splitlines())}
    with gzip.open(root/'resources/anel/quart.gz') as f:raw=np.frombuffer(f.read(),'u1').reshape(96,512,512)
    lut=np.array([ids[k] for k in (root/'resources/anel/names.txt').read_text().splitlines()])
    keys=['block','sample','resolver','biome']
    counts={k:0 for k in keys}
    counts.update(changed_chunks=0,wrong_quarts=0)
    chunks=cells()
    for world in (a,b):
        if set(world.d.glob('*.bin'))!={world.d/f'{x}_{z}.bin' for x,z in chunks}:raise ValueError('chunk coverage')
    with gzip.open(out/'differences.csv.gz','wt',compresslevel=3) as file:
        writer=csv.writer(file)
        writer.writerow(['kind','x','y','z','direct','inverse'])
        for x,z in sorted(chunks):
            def read(world):
                ar=np.frombuffer(zlib.decompress((world.d/f'{x}_{z}.bin').read_bytes()),'>u2')
                if ar.size!=199680:raise ValueError((x,z,'invalid length'))
                return np.split(ar,[98304,99840,101376])
            u,v=read(a),read(b)
            if -64<=x<64 and -64<=z<64:
                expected=lut[raw[:,256+4*z:260+4*z,256+4*x:260+4*x]].ravel()
                counts['wrong_quarts']+=int(np.count_nonzero(u[2]!=expected))
            different=False
            for name,old,new,step in zip(keys,u,v,(1,4,4,1)):
                idx=np.flatnonzero(old!=new)
                if not idx.size:continue
                different=True
                counts[name]+=int(idx.size)
                side=16//step
                for i in idx:
                    writer.writerow([name,16*x+int(i%side)*step,-64+int(i//(side*side))*step,16*z+int(i//side%side)*step,old[i],new[i]])
            counts['changed_chunks']+=int(different)
    def starts(world):
        # Starting boxes can move when a template lands on the floor during FEATURES.
        return set(tuple(l.split()[:4]) for l in (world.d/'starts.tsv').read_text().splitlines())
    delta=sorted(starts(a)^starts(b))
    write(out/'order.json',dict(checked_chunks=len(chunks),different_starts=delta,**counts),bool(delta) or any(counts.values()))
if __name__=='__main__':compare(*sys.argv[1:])
