"""Apply the v49 igloo move to freshly generated resources."""
import io,json,gzip,nbtlib as n,numpy as np
X,Z=-288,-672

def relocate(root,data):
 inputs=root/'inputs'
 data['anel/starts.txt']=(inputs/'starts46.txt').read_bytes()
 data['anel/-560_-512.nbt']=(inputs/'igloo_base.nbt').read_bytes()
 f=n.File.parse(io.BytesIO(gzip.decompress(data.pop('anel/-560_-512.nbt'))))
 dx,dz=X+560,Z+512
 f['ChunkX']=n.Int(X//16);f['ChunkZ']=n.Int(Z//16)
 for piece in f['Children']:
  piece['TPX']=n.Int(piece['TPX']+dx);piece['TPZ']=n.Int(piece['TPZ']+dz)
  piece['BB']=n.IntArray(np.array(piece['BB'])+[dx,0,dz]*2)
 assert len(f['Children'])==8
 out=io.BytesIO();f.write(out)
 data[f'anel/{X}_{Z}.nbt']=gzip.compress(out.getvalue(),mtime=0)
 rows=[s for s in data['anel/starts.txt'].decode().splitlines() if not s.startswith('-464 -400 ')]
 rows=[s.replace('-560 -512 igloo',f'{X} {Z} igloo') for s in rows]
 assert len(rows)==54 and sum(' igloo ' in s for s in rows)==2
 data['anel/starts.txt']=('\n'.join(rows)+'\n').encode()
 # Feather a small snow clearing into the hillside before generation.
 plan=np.frombuffer(gzip.decompress(data['anel/plan.gz']),'u1').reshape(3,2048,2048).copy()
 i,j=Z+1029,X+1029
 site=plan[0,i-14:i+15,j-14:j+15]
 assert not plan[1,i-14:i+15,j-14:j+15].any()
 z,x=np.mgrid[-14:15,-14:15]
 k=np.clip((14-np.hypot(x,z))/7,0,1)
 site[:]=np.rint(site+(np.median(site[10:19,10:19])-site)*k*k*(3-2*k))
 data['anel/plan.gz']=gzip.compress(plan.tobytes(),mtime=0)

 layout=json.loads((inputs/'structures46.json').read_text())
 layout=[row for row in layout if row[1:3]!=[-464,-400]]
 for row in layout:
  if row[1:3]==[-560,-512]:
   row[1:]=[X,Z,[[int(v) for v in piece['BB']] for piece in f['Children']]]
 (inputs/'structures.json').write_text(json.dumps(layout))
