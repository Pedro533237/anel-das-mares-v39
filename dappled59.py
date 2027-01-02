"""Mudança local da floresta, mantendo o relevo, as águas e o subsolo."""
from margem import ROOT,DEST,ler
import numpy as np,json,gzip
from scipy import ndimage as nd
from biomas56 import CAVE,fragments
# Contorno da marcação no recorte, aproximado à grade de 4 blocos.
P=[(39,692),(81,647),(107,641),(131,649),(141,698),(159,737),(185,757),(207,752),(229,717),(264,708),(315,680),(353,648),(381,646),(395,657),(379,709),(348,735),(308,753),(294,786),(303,804),(356,854),(358,879),(327,892),(270,883),(225,850),(196,868),(190,905),(164,920),(125,922),(90,850),(119,782),(83,789),(52,760)]
def mask():
    z,x=np.mgrid[-1022:1024:4,-1022:1024:4]
    a=np.zeros_like(x,bool)
    for (i,j),(k,l) in zip(P,P[1:]+P[:1]):
        if l==j:continue
        a^=((j>z+940)!=(l>z+940))&(x-150 < i+(k-i)*(z+940-j)/(l-j))
    return nd.gaussian_filter(a.astype(float),1.65)>.49+.095*np.sin(x/9+z/13)+.065*np.cos(x/5-z/6)
def move(data):
    q,zone=data['quart'],data['zone']
    h,w,_=data['plan']
    s=q[31].copy()
    old=s==36
    assert old.sum()==449
    z,x=np.mgrid[-1022:1024:4,-1022:1024:4]
    # Manter o brejo junto aos córregos e a faixa de terra úmida na margem sul.
    wet=(w>0).reshape(512,4,512,4).any(axis=(1,3))
    line=np.interp(x,[192,248,273,301,341,364,408,447,480],[-210,-204,-192,-162,-176,-188,-192,-161,-166])
    edge=(np.abs(z-line)<=9)|nd.binary_dilation(wet)
    target=mask()&((s==16)|((s==38)&~edge&~wet))
    lab,n=nd.label(target)
    target &= np.bincount(lab.ravel())[lab]>=32
    s[old]=16
    s[target]=36
    # Limpar pontas desconectadas de floresta escura sem tocar nos picos.
    tiny=fragments(s)[1]&(s==16)
    lab,n=nd.label(tiny)
    for k in range(1,n+1):
        piece=lab==k
        if (nd.binary_dilation(piece)&target).any():
            target|=piece
            s[piece]=36
    change=old|target
    for layer in q:
        np.copyto(layer,s,where=change&~np.isin(layer,CAVE))
    zone[0,old.repeat(4,0).repeat(4,1)]=29
    zone[0,target.repeat(4,0).repeat(4,1)]=45
    assert not (old&(s==36)).any()
    assert not ((w>0).reshape(512,4,512,4).all(axis=(1,3))&target).any()
    assert (s==36).sum()>1800
    assert fragments(s)[0]<=8,fragments(s)[0]
    lab,n=nd.label(target)
    counts=np.bincount(lab.ravel())[1:]
    assert counts.min()>=16
    return dict(old_removed=int(old.sum()),new_cells=int(target.sum()),sections=(counts*16).tolist())
if __name__=='__main__':
    data={key:ler(DEST,key) for key in ['plan','quart','zone']}
    result=move(data)
    print(result)
    for key in ['quart','zone']:
        (DEST/(key+'.gz')).write_bytes(gzip.compress(data[key].tobytes(),compresslevel=6,mtime=0))
    (ROOT/'results/dappled59.json').write_text(json.dumps(result,indent=2))
