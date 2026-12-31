"""Translate only the existing village record and its 87 template anchors."""
from pathlib import Path
import nbtlib as n
import json
ROOT=Path(__file__).resolve().parent
def build():
 r=ROOT/'resources/anel'
 orig=ROOT/'inputs/village45.nbt'
 f=n.load(orig)
 dx,dz=-336,176
 f['ChunkX']=n.Int(-30);f['ChunkZ']=n.Int(-35)
 bounds=[]
 for c in f['Children']:
  for key,shift in [('PosX',dx),('PosZ',dz)]:c[key]=n.Int(c[key]+shift)
  for j in c['junctions']:
   for key,shift in [('source_x',dx),('source_z',dz)]:j[key]=n.Int(j[key]+shift)
  b=[int(v)+d for v,d in zip(c['BB'],[dx,0,dz]*2)]
  c['BB']=n.IntArray(b);bounds.append(b)
 assert len(bounds)==87
 import gzip
 with gzip.GzipFile(r/'-480_-560.nbt','wb',mtime=0) as out:f.write(out)
 p=ROOT/'inputs/structures46.json'
 a=json.loads((ROOT/'inputs/structures45.json').read_text())
 for v in a:
  if v[0]=='village_snowy':v[1:]=[-480,-560,bounds]
 p.write_text(json.dumps(a))
 s=r/'starts.txt';s.write_text(s.read_text().replace('-144 -736 village_snowy','-480 -560 village_snowy'))
if __name__=='__main__':build()
