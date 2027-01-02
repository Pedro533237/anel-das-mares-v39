"""Verifica o banhado gerado, incluindo plantas com água e contatos diagonais."""
from common import *
from margem import ler
from surface import inspect
from scipy import ndimage as nd
world=World(sys.argv[1])
box=np.s_[1024-320:1024-48,1024+176:1024+784]
h,w,_=plan()
before=ler(root/'inputs','plan56')
extra=w>before[1]
assert extra.sum()==extra[box].sum()>0
blocks=world.region(176,-320,783,-49,0,71)
v=world.cat[blocks]
checks=inspect(v,h[box],w[box])
wet=np.isin(v[62],[2,3,4])
checks['unfilled']=(w[box]>0)&~wet
checks['not_source']=extra[box]&(v[62]!=2)
water=w>0
water[box]=wet
label=nd.label(water,np.ones((3,3)))[0]
bad=(label==label[1024,1224])&extra
report=dict(new_water_columns=int(extra.sum()),connected_to_central=int(bad.sum()),height_errors=world.heights(),columns=int(wet.size))
for k,m in checks.items():
 report[k]=int(m.sum())
 if m.any():
  j,i=np.where(m)
  print(k,np.column_stack([i+176,j-320])[:5],np.unique(world.name[blocks[62,m]])[:12])
write(sys.argv[2],report,report['connected_to_central'] or report['height_errors'] or any(m.any() for m in checks.values()))
