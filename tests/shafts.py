"""Measure clear vertical drops and continuous descending voids across deepslate."""
from common import *
from scipy import ndimage as nd
def probe(d):
 w=World(d)
 grid=np.ones((53,2048,2048),bool)
 for j in range(-64,64):
  for i in range(-64,64):
   a=w.read(i,j)[0]
   grid[:,1024+16*j:1040+16*j,1024+16*i:1040+16*i]=w.cat[a[32:85]]==0
 return grid
def measure(g):
 out={}
 for y in [-8,-14,-20,-30]:
  through=g[y+32:43].all(0)
  lab,n=nd.label(through);sizes=np.bincount(lab.ravel())[1:]
  out[str(y)]=dict(columns=int(through.sum()),areas=int((sizes>=20).sum()),largest=int(sizes.max(initial=0)))
 # A 3x3 horizontal cross-section that can move one block sideways per layer.
 run=None
 for layer in g[42:11:-1]:
  air=nd.minimum_filter(layer,size=3,mode='constant')
  run=air if run is None else air&nd.binary_dilation(run)
 out['wide_to_minus20']=int(run.sum())
 return out
if __name__=='__main__':
 g=probe(sys.argv[1]);out=measure(g)
 if len(sys.argv)>3:np.save(sys.argv[3],g)
 ref=root/'inputs/shafts41.json'
 write(sys.argv[2],out,ref.exists() and any(out[k]['columns']>=json.loads(ref.read_text())[k]['columns']for k in ['-14','-20']))
