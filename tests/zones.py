"""Rebuild the 2-D priority mask from the archived v41 FULL air sample."""
from shafts import *
def zones(g):
 through=g[18:43].all(0)
 # Include broad descending inclines. A 3x3 section may step sideways at each elevation.
 run=None
 for layer in g[42:14:-1]:
  air=nd.minimum_filter(layer,size=3,mode='constant')
  run=air if run is None else air&nd.binary_dilation(run)
 lab,n=nd.label(run|through)
 big=(lab>0)&(np.bincount(lab.ravel())[lab]>=40)
 radius=nd.distance_transform_edt(~big)
 field=nd.gaussian_filter(np.clip((9-radius)/8,0,1),2.6)
 protected=np.zeros_like(big)
 for k,x,z,boxes in planned:
  for x0,y0,z0,x1,y1,z1 in boxes:
   if y0>30 or y1< -38: continue
   protected[max(0,z0+1021):max(0,z1+1028),max(0,x0+1021):max(0,x1+1028)]=1
 field*=np.clip((nd.distance_transform_edt(~protected)-3)/11,0,1)
 field*=np.clip(nd.distance_transform_edt(np.pad(np.ones_like(big),1))[1:-1,1:-1]/20,0,1)
 print('Cave mask columns:',(field>.01).sum())
 with gzip.GzipFile(root/'resources/anel/shafts.gz','wb',mtime=0)as f:f.write(np.rint(255*field).astype('u1').tobytes())
if __name__=='__main__':zones(np.load(sys.argv[1]))
