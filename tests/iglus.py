import sys

from common import *
d=World(sys.argv[1])
names={int(k):v for k,v in [s.split() for s in (d.d/'biomes.txt').read_text().splitlines()]}
assert sum(' igloo ' in s and all(-64<=int(k)<64 for k in s.split()[:2]) for s in (d.d/'starts.tsv').read_text().splitlines())==2
for x,z in [(-288,-672),(-176,-432),(-560,-512),(-464,-400)]:
 b=d.region(x,z,x+15,z+15,35,125)
 n=d.name[b];print(x,z)
 for item in ['red_bed','furnace','ladder','chest','spruce_trapdoor','brewing_stand']:
  y,r,c=np.where(n==item)
  if len(y):print(item,len(y),int(x+c[0]),int(y[0]+35),int(z+r[0]))
 assert bool((n=='red_bed').any())==(x in [-288,-176])
 if x==-288:
  assert (n=='ladder').any() and (n=='chest').any()
  raw=np.frombuffer(zlib.decompress((d.d/f'{x//16}_{z//16}.bin').read_bytes()),'>u2')[101376:].reshape(384,16,16)
  print(np.unique([names[k] for k in raw[155,1:10,1:10].ravel()]))
