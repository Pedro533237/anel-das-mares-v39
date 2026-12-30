from pathlib import Path
import numpy as np,json,zlib,gzip,sys
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from areas import areas
planned=json.loads((root/'inputs/structures.json').read_text())
def cells(regions=areas):
    return {(x,z) for x0,z0,x1,z1 in regions for x in range(x0,x1+1) for z in range(z0,z1+1)}
def plan():
    with gzip.open(root/'resources/anel/plan.gz') as f:return np.frombuffer(f.read(),'u1').reshape(3,2048,2048).astype('i2')
def decode(f):
    v=np.frombuffer(zlib.decompress(f),'>u2')
    if v.size not in (99840,199680):raise ValueError('truncated chunk')
    return v[:98304].reshape(384,16,16),v[98304:99840].reshape(96,4,4)
class World:
    def __init__(self,path):
        self.d=Path(path)
        self.cat=np.full(65536,255,'u1')
        self.name=np.full(65536,'',object)
        for l in (self.d/'states.txt').read_text().splitlines():
            k,t,n,*_=l.split()
            self.cat[int(k)]=int(t)
            self.name[int(k)]=n
    def read(self,x,z):
        return decode((self.d/f'{x}_{z}.bin').read_bytes())
    def region(self,x0,z0,x1,z1,y0=-64,y1=319):
        a=np.empty((y1-y0+1,z1-z0+1,x1-x0+1),'u2')
        for x in range(x0//16,x1//16+1):
            for z in range(z0//16,z1//16+1):
                i=max(16*x,x0);j=max(16*z,z0)
                w=min(16*x+16,x1+1)-i;l=min(16*z+16,z1+1)-j
                a[:,j-z0:j-z0+l,i-x0:i-x0+w]=self.read(x,z)[0][y0+64:y1+65,j%16:j%16+l,i%16:i%16+w]
        return a
    def heights(self):
        errors=(self.d/'height.tsv').read_text().splitlines()
        if errors:print('incoherent heightmaps',len(errors),errors[:3])
        return len(errors)
def write(out,report,failed):
    print(json.dumps(report,indent=1))
    Path(out).write_text(json.dumps(report,indent=1)+'\n')
    sys.exit(int(bool(failed)))
