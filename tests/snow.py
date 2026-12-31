"""Sample a fixed area of the eastern range in native FULL chunks. Count column footprints."""
from common import *
from scipy import ndimage as nd
def compare(path):
 d=World(path)
 z,x=np.mgrid[-777:-464,-170:5]
 a=d.region(-170,-777,4,-465,60,212)
 snow=np.isin(d.name,['snow','snow_block','powder_snow'])[a].any(axis=0)
 labels,n=nd.label(snow,np.ones((3,3)))
 sizes=np.bincount(labels.ravel())
 # Count snow on both terrain and tree crowns. Never count a column twice.
 def report(mask):
  return dict(columns=int(mask.sum()),snow=int((snow&mask).sum()))
 area={}
 area['riverside']=report((x>=-48)&(x<=-12)&(z>=-625)&(z<=-502))
 area['valley_exit']=report((x+151)**2+(z+538)**2<=11**2)
 area['foremost_tip']=report((x+100)**2+(z+489)**2<=11**2)
 area['summit']=report((x+84)**2+(z+554)**2<=18**2)
 area['village_ridge']=[]
 for cx,cz in [(-73,-657),(-50,-686),(-36,-710),(-32,-739)]:
  area['village_ridge'].append(dict(x=cx,z=cz,**report((x-cx)**2+(z-cz)**2<=12**2)))
 area['patches']=[]
 for k in np.argsort(sizes[1:])[::-1]+1:
  if sizes[k]<8:break
  m=labels==k
  area['patches'].append(dict(columns=int(sizes[k]),center=[round(x[m].mean()),round(z[m].mean())]))
 return area
if __name__=='__main__':
 a=compare(sys.argv[1])
 ok=all(a[k]['snow']==0 for k in ('riverside','valley_exit','foremost_tip'))
 ok &= all(v['snow']>=v['columns']*.80 for v in a['village_ridge']+[a['summit']])
 write(sys.argv[2],a,not ok)
