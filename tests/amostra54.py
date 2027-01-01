from common import *
from surface import inspect
from collections import Counter
d=World(sys.argv[1])
h,w,_=plan()
totals=Counter()
fail=d.heights()
for i,j,k,l in [(12,-16,32,-9),(-24,-17,-13,-12),(-40,-36,-37,-30),(-4,-4,3,3)]:
 sl=np.s_[j*16+1024:16*l+1040,i*16+1024:k*16+1040]
 v=d.cat[d.region(16*i,16*j,16*k+15,16*l+15,0,68)]
 err=inspect(v,h[sl],w[sl])
 totals.update({t:int(m.sum()) for t,m in err.items()})
 totals['agua']+=int((w[sl]==62).sum())
 totals['colunas']+=int(w[sl].size)
 fail+=sum(int(m.sum()) for m in err.values())
print(dict(totals))
for i,j,k,l in [(-24,-17,-13,-12)]:
 v=d.region(16*i,16*j,16*k+15,16*l+15,61,150)
 snow=int(np.isin(d.name,['snow','snow_block'])[v].sum())
 print('Neve isolada',i,j,snow)
 fail+=snow>0
lut={int(i):n for i,n in [line.split() for line in (d.d/'biomes.txt').read_text().splitlines()]}
for x,z,tipo in [(-560,-500,'snowy_taiga'),(-170,-660,'taiga'),(-300,-240,'taiga'),(363,-192,'swamp')]:
 a,b=d.read(x//16,z//16)
 y=int(h[z+1024,x+1024])
 real=lut[b[(max(62,y)+64)//4,(z%16)//4,(x%16)//4]]
 print(x,y,z,real,d.name[a[y+65,z%16,x%16]])
 fail+=real!='minecraft:'+tipo
 # Confere cobertura de neve no terreno exposto.
 if tipo=='snowy_taiga':fail+=d.name[a[y+65,z%16,x%16]]!='snow'
v=d.cat[d.region(200,440,200,440,-54,45)][:,0,0]
espacos=''.join('1' if cat==0 else '0' for cat in v)
print('Maior vão vertical em X 200, Z 440',max(map(len,espacos.split('0'))))
markers=dict(ancient_city='reinforced_deepslate',stronghold='end_portal_frame',trial_chambers='trial_spawner',mineshaft='rail',mineshaft_mesa='rail',trail_ruins='suspicious_gravel')
for name,x,z,boxes in planned:
 if name not in markers:continue
 a=np.array(boxes)
 lo=a[:,:3].min(0);hi=a[:,3:].max(0)
 v=d.region(lo[0],lo[2],hi[0],hi[2],lo[1]-2,hi[1]+3)
 yy,zz,xx=np.where((d.name==markers[name])[v])
 print(name,markers[name],len(xx))
 fail+=len(xx)<(12 if name=='stronghold' else 1)
 if not len(xx): continue
 air=(d.cat[v]==0)
 ground=np.isin(d.name,['deepslate','stone','deepslate_tiles','polished_deepslate','deepslate_bricks','stone_bricks','mossy_stone_bricks','oak_planks','dark_oak_planks','cracked_stone_bricks','tuff_bricks','polished_tuff','smooth_basalt','gray_wool','cyan_wool','sculk','chiseled_tuff','terracotta','orange_terracotta','granite','andesite','dirt','gravel','grass_block','coarse_dirt','cobbled_deepslate'])[v]
 y1,z1,x1=np.where(air[1:-1]&air[2:]&ground[:-2])
 if len(y1):
  k=((x1-np.median(xx))**2+(y1+1-np.median(yy))**2+(z1-np.median(zz))**2).argmin()
  print('livre',x1[k]+lo[0],y1[k]+lo[1]-1,z1[k]+lo[2])
 else: print('sem ponto de visita')
sys.exit(int(fail>0))
