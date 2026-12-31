"""Diagnostics on FULL chunks. Use a matching plan for each version."""
from common import *
from scipy import ndimage as nd
from collections import Counter
def scan(path,out,old_plan=None):
 d=World(path);h,w,g=plan()
 if old_plan:
  with gzip.open(old_plan) as f:h,w,g=np.frombuffer(f.read(),'u1').reshape(3,2048,2048).astype('i2')
 bm=np.load(root/'inputs/relevo.npz')['bm']
 def mask(*words):return np.isin(d.name,words)
 soil=mask('grass_block','podzol','coarse_dirt','dirt','rooted_dirt','dirt_path')
 land=soil|mask('stone','deepslate','gravel','sand','sandstone','mycelium','andesite','diorite','granite','clay','mud','red_sand','terracotta','calcite','tuff','packed_ice','snow_block')
 logs=mask('spruce_log','spruce_wood')
 beach=np.isin(bm,[10,14])&(w==0)
 ocean=np.isin(bm,[12,23,24,25,26,27,28,37,38])&(w==62)
 top=np.empty(h.shape,'i2')
 soilmap=np.zeros_like(beach)
 over=np.zeros((64,2048,2048),bool)
 yair=np.zeros((106,2048,2048),bool)
 stems=np.zeros_like(beach)
 yellow=np.zeros_like(beach)
 y63=np.zeros_like(beach)
 sandstone=mask('sandstone')
 dirt=soil|mask('mud','sand','red_sand','gravel','sandstone','red_sandstone')
 for z in range(-64,64):
  for x in range(-64,64):
   a=d.read(x,z)[0]
   sl=np.s_[1024+16*z:1040+16*z,1024+16*x:1040+16*x]
   t=319-np.argmax(land[a][::-1],axis=0)
   top[sl]=t
   soilmap[sl]=soil[np.take_along_axis(a,(t+64)[None],0)[0]]
   over[:,sl[0],sl[1]]=d.cat[a[126:190]]!=0
   stems[sl]=logs[a[127:149]].any(0)
   yellow[sl]=sandstone[a[114:130]].any(0)
   y63[sl]=dirt[a[127]]
   yair[:,sl[0],sl[1]]=d.cat[a[10:116]]==0
 def points(m):
  j,i=np.where(m);return np.column_stack([i-1024,j-1024])[:8].tolist()
 outdata={}
 severe=(h-top>=12)&(w==0)
 for k,mm in [('total',w==0),('low',h<95),('high',h>=130),('plains',np.isin(bm,[13,22]))]:
  l,num=nd.label(severe&mm)
  sizes=np.bincount(l.ravel())[1:]
  outdata[k]=[int((severe&mm).sum()),int((sizes>=50).sum()),int(sizes.max(initial=0))]
 s=soilmap&beach
 outdata['beach_soil']=[int(s.sum()),int(beach.sum()),points(s)]
 for k,m in [('floating_terrain_y63',y63&(w>0)),('cold_sandstone',yellow&(bm==10))]:
  outdata[k]=[int(m.sum()),points(m)]
 r,c=np.ogrid[-1024:1024,-1024:1024]
 coast=nd.distance_transform_edt(w==0)
 for x,z in [(-173,-428),(-461,-396),(-557,-508)]:
  roi=((c-x)**2+(r-z)**2<90**2)&(h<=78)&(coast<35)
  outdata[str(x)]=[int((roi&stems).sum()),int(roi.sum()),int((roi&np.isin(bm,[10,14])).sum())]
 lab,num=nd.label(over)
 supported=np.zeros(num+1,bool);supported[lab[0]]=True
 supported[0]=True
 floating=(~supported[lab])&ocean[None]
 count=Counter()
 for y,j,i in zip(*np.where(floating)):
  x,z=int(i)-1024,int(j)-1024
  count[d.name[d.read(x//16,z//16)[0][y+126,z%16,x%16]]]+=1
 outdata['floating']=[int(floating.sum()),count,points(floating.any(axis=0))]
 del lab,over,floating
 tall=nd.minimum_filter1d(yair,size=15,axis=0,mode='constant')
 for k,mm in [('high',h>=130),('low',h<95)]:
  outdata['large_'+k]=[int(tall[:,mm].sum()),int(mm.sum()),round(float(tall[:,mm].mean()),6)]
 outdata['igloo_17']=int((stems&((c+173)**2+(r+428)**2<17**2)).sum())
 print(json.dumps(outdata));Path(out).write_text(json.dumps(outdata,indent=1))
 if old_plan:return
 limits=json.loads((root/'results/before.json').read_text())
 problems=[outdata['total'][1]>=limits['total'][1],outdata['plains'][0]>=limits['plains'][0],outdata['large_low'][2]>=limits['large_low'][2],outdata['large_high'][2]<=outdata['large_low'][2],outdata['-173'][0]>=limits['-173'][0],outdata['igloo_17']]
 problems += [outdata[k][0] for k in ['floating','beach_soil','floating_terrain_y63','cold_sandstone']]
 sys.exit(int(any(problems)))
if __name__=='__main__':scan(*sys.argv[1:])
