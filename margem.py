"""Ajustes locais na base da v49, sem alterar as águas ou a geração subterrânea."""
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
import gzip,json

ROOT=Path(__file__).resolve().parent
BASE=ROOT/'inputs/v49'
DEST=ROOT/'resources/anel'
FRIOS=('snowy_taiga','snowy_plains','grove','snowy_slopes','snowy_beach','jagged_peaks','frozen_peaks','frozen_river','ice_spikes')
NUCLEOS=((-361,-580),(-279,-433),(-54,-743),(-84,-552))
def ler(pasta,nome):
 forma=(96,512,512) if nome=='quart' else (-1,2048,2048)
 return np.frombuffer(gzip.decompress((pasta/(nome+'.gz')).read_bytes()),'u1').reshape(forma).copy()
def suave(t):
 t=np.clip(t,0.,1.)
 return t*t*(3-2*t)
def aplicar(origem=BASE,destino=DEST):
 plano=ler(origem,'plan')
 h,w,_=plano
 q=ler(origem,'quart')
 zona=ler(origem,'zone')
 nomes=(destino/'names.txt').read_text().splitlines()
 def idb(n):return nomes.index('minecraft:'+n)
 def ids(ns):return [idb(n) for n in ns]
 def full(m):return m.repeat(4,0).repeat(4,1)
 sup=q[31].copy()
 def pintar(m,n,code):
  sup[m]=idb(n)
  zona[0,full(m)]=code
 # Mesma faixa ocidental da v52. Não desloca a neve sobre a taiga do vale.
 z,x=np.ogrid[-1022:1024:4,-1022:1024:4]
 sl=np.s_[2::4,2::4]
 fixo=ler(destino,'access')[0]>0
 for _,_,_,boxes in json.loads((ROOT/'inputs/structures.json').read_text()):
  for i,y,j,k,m,l in boxes:
   if m>=40 and -1024<=i<=k<1024 and -1024<=j<=l<1024:
    fixo[j+1024:l+1025,i+1024:k+1025]=True
 limite=nd.maximum_filter(fixo,size=7)[sl]
 rng=np.random.default_rng(26427022)
 def campo(span):
  n=2048//span+1
  return np.clip(nd.zoom(rng.standard_normal((n,n)).astype('f'),2048/n,order=3)[sl],-2,2)
 ruido=campo(17)*4+campo(7)*2
 faixa=np.minimum(np.hypot((x+539+.27*(z+516))/98,(z+516)/88),
                  np.hypot((x+487-.28*(z+477))/99,(z+477)/63))
 oeste=(faixa<1+ruido/68)&(w[sl]==0)
 bosque=oeste&~limite&np.isin(sup,ids(['taiga','old_growth_spruce_taiga','old_growth_pine_taiga','forest','windswept_hills','windswept_forest','birch_forest','plains']))
 pintar(bosque,'snowy_taiga',1)
 # Preserva a faixa de neve contínua de cada maciço e a enseada do iglu.
 frio=np.isin(sup,ids(FRIOS))
 lab,_=nd.label(frio)
 manter={lab[(z+1024)//4,(x+1024)//4] for x,z in NUCLEOS}
 assert 0 not in manter and len(manter)==4
 solto=frio&~np.isin(lab,list(manter))
 praia=solto&(sup==idb('snowy_beach'))
 terra=w[2::4,2::4]==0
 pintar(solto&terra,'taiga',8)
 pintar(praia&terra,'beach',14)
 pintar(solto&~terra,'ocean',12)
 # Preserva o oceano glacial ao norte. Remove apenas manchas desconectadas.
 gelo=np.isin(sup,ids(('deep_frozen_ocean','frozen_ocean')))
 lab,_=nd.label(gelo)
 ponto=gelo&(np.bincount(lab.ravel())[lab]<100)
 pintar(ponto&(sup==idb('deep_frozen_ocean')),'deep_cold_ocean',24)
 pintar(ponto&(sup==idb('frozen_ocean')),'cold_ocean',25)
 # A baixada segue a mata entre o pântano e a costa. Só trabalha em solo seco.
 z,x=np.ogrid[-1024:1024,-1024:1024]
 eixo=-195+7*np.sin((x-260)/31)+3*np.cos(x/12)
 largura=33+6*np.cos(x/24)+3*np.sin(x/11)
 margem=largura-np.abs(z-eixo)+2.5*np.cos(z/7+x/13)+1.6*np.sin(z/5-x/8)
 margem=np.minimum(margem,np.minimum(x-196,486-x))
 permitir=(w==0)&~np.isin(zona[0],[20,11,35])&(ler(destino,'access')[0]==0)
 faixa=(margem>0)&permitir
 # Mantém água, leito e ilhas da v49. O interior do brejo fica logo acima do mar.
 escala=suave((margem+12)/31)*suave((486-x)/30)*permitir
 solo=64+1.35*np.sin(x/17+z/21)+.8*np.cos(x/9-z/8)
 h[:]=np.rint(h-escala*np.maximum(0,h-solo))
 blocos=faixa[2::4,2::4]&~np.isin(sup,ids(('river','frozen_river','pale_garden','mangrove_swamp')))
 pintar(blocos,'swamp',36)
 # Aplica o bioma acima de Y 35 e limpa o resíduo de neve nas encostas expostas.
 mudou=sup!=q[31]
 q[25:,mudou]=sup[mudou]
 gelados=ids(FRIOS+('deep_frozen_ocean','frozen_ocean'))
 temperado=~np.isin(sup,gelados)
 for camada in q[25:]:
  antigo=temperado&np.isin(camada,gelados)
  camada[antigo]=sup[antigo]
 for nome,arr in [('plan',plano),('quart',q),('zone',zona)]:
  (destino/(nome+'.gz')).write_bytes(gzip.compress(arr.tobytes(),compresslevel=6,mtime=0))
 print('Células de neve removidas',int(solto.sum()),'pântano',int(blocos.sum()))
if __name__=='__main__':aplicar()
