"""Compare resolver with atlas at quart coordinates. Also check Minecraft's block biome
selection against its local source cells. Missing outer neighbours are counted separately."""
from common import *
d=World(sys.argv[1])
rev={n:int(i) for i,n in map(str.split,(d.d/'biomes.txt').read_text().splitlines())}
lut=np.array([rev[s] for s in (root/'resources/anel/names.txt').read_text().splitlines()])
with gzip.open(root/'resources/anel/quart.gz') as f: q=np.frombuffer(f.read(),'u1').reshape(96,512,512)
bad=offset=0
field=np.empty(q.shape,'u2');surface=np.empty((2048,2048),'u2')
h=np.maximum(plan()[0],62)+64
y,x=np.indices((16,16))
for j in range(128):
 for i in range(128):
  data=np.frombuffer(zlib.decompress((d.d/f'{i-64}_{j-64}.bin').read_bytes()),'>u2')
  qidx=np.s_[:,4*j:4*j+4,4*i:4*i+4]
  field[qidx]=data[98304:99840].reshape(96,4,4)
  resolved=data[99840:101376].reshape(96,4,4)
  bad+=int(np.count_nonzero(resolved!=lut[q[qidx]]))
  idx=np.s_[16*j:16*j+16,16*i:16*i+16]
  surface[idx]=data[101376:].reshape(384,16,16)[h[idx],y,x]
grid=lut[q]
changed=field!=grid
iy,iz,ix=np.nonzero(changed);edge=(iz==0)|(ix==0)
ok=np.zeros(iy.shape,bool)
for a in (0,1):
 for b in (0,1):
  for c in (0,1):
   ok|=field[iy,iz,ix]==grid[np.maximum(0,iy-a),np.maximum(0,iz-b),np.maximum(0,ix-c)]
outside=int(np.sum(~ok&~edge))
s=q[31];check=lut[s];diff=surface!=check.repeat(4,0).repeat(4,1)
z,x=np.nonzero(diff);near=np.zeros(z.shape,bool)
for a in (0,1):
 for b in (0,1):
  near|=surface[z,x]==check[np.clip((z-2)//4+a,0,511),np.clip((x-2)//4+b,0,511)]
stray=int(np.sum(~near&(z>=2)&(z<2046)&(x>=2)&(x<2046)))
if len(sys.argv)>3:
 inv=np.full(256,255,'u1');inv[lut]=np.arange(len(lut))
 inv[surface].tofile(sys.argv[3])
write(sys.argv[2],dict(checked=q.size,resolver_errors=bad,shifted_samples=int(len(iy)),shifted_outside_grid_edge=int(np.sum(~ok&edge)),distant_samples=outside,surface_columns=surface.size,surface_different_from_flat_quart=int(len(z)),surface_unmatched_at_edge=int((~near).sum()-stray),surface_unmatched_interior=stray),bad or outside or stray)
