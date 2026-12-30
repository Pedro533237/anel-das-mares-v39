"""Optional: import the v38 starts, quart biomes and raised ponds, read-only."""
from pathlib import Path
import io,json,sys,zlib,re,gzip
import numpy as np
import nbtlib as n
ROOT=Path(__file__).resolve().parent
IN=ROOT/'inputs'
OUT=ROOT/'resources/anel'
world=Path(sys.argv[1])/'dimensions/minecraft/overworld/region'
def read(x,z):
    p=world/f'r.{x//32}.{z//32}.mca'
    with p.open('rb') as f:
        f.seek(4*(x%32+32*(z%32)))
        addr=int.from_bytes(f.read(3),'big')*4096
        if not addr:raise ValueError((x,z))
        f.seek(addr)
        size=int.from_bytes(f.read(4),'big')
        if size<=1:raise ValueError(('invalid chunk size',x,z,size))
        if f.read(1)!=b'\2':raise ValueError('compression')
        return zlib.decompress(f.read(size-1))
def unpack(a,w):
    size=len(a['palette'])
    if size==1:return np.zeros((w,w,w),int)
    bits=max(4 if w==16 else 1,(size-1).bit_length())
    idx=np.arange(w**3,dtype='u8')
    k=64//bits
    return ((np.asarray(a['data'],dtype='u8')[idx//k]>>(bits*(idx%k)))&((1<<bits)-1)).reshape(w,w,w)
starts=json.loads((IN/'structures.json').read_text())
if len(starts)!=55 or len(set((x,z) for _,x,z,_ in starts))!=55:raise ValueError('starts')
with (OUT/'starts.txt').open('w') as out:
    for name,x,z,b in starts:
        t=n.File.parse(io.BytesIO(read(x//16,z//16)))['structures']['starts']['minecraft:'+name]
        assert int(t['ChunkX'])*16==x and int(t['ChunkZ'])*16==z and len(t['Children'])==len(b)
        n.File(t).save(OUT/f'{x}_{z}.nbt',gzipped=True)
        print(x,z,name,len(b),file=out)
print('55 starts')
biomes=np.zeros((96,512,512),'u1')
names={}
ponds=[]
pat=re.compile(b'\x0a\x00\x0cnoise_biomes')
for z in range(-64,64):
    for x in range(-64,64):
        d=read(x,z)
        tags=list(pat.finditer(d))
        assert len(tags)==24
        for j,m in enumerate(tags):
            a=n.Compound.parse(io.BytesIO(d[m.end():]))
            pal=np.array([names.setdefault(str(key),len(names)) for key in a['palette']])
            biomes[4*j:4*j+4,4*z+256:4*z+260,4*x+256:4*x+260]=pal[unpack(a,4)]
        if -7<=x<7 and -7<=z<7:
            u=n.File.parse(io.BytesIO(d)); v=[]
            for s in u['sections'][7:9]:
                a=s['block_states']
                pal=np.array([str(p if isinstance(p,str) else p.get('id',p.get('',''))) in ('minecraft:water','minecraft:seagrass','minecraft:tall_seagrass') for p in a['palette']])
                v.append(pal[unpack(a,16)])
            w=np.concatenate(v)
            for k,i in np.argwhere(w[15:].any(axis=0)):
                y=int(np.where(w[:,k,i])[0].max())
                floor=y
                while floor>=0 and w[floor,k,i]:floor-=1
                if (16*x+i)**2+(16*z+k)**2<10000:ponds.append([16*x+int(i),16*z+int(k),48+floor,48+y])
(OUT/'names.txt').write_text('\n'.join(names)+'\n')
with gzip.open(OUT/'quart.gz','wb') as f:f.write(biomes.tobytes())
(IN/'ponds.json').write_text(json.dumps(ponds))
print(len(ponds),names)
