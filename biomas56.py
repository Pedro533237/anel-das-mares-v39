"""Elimina fragmentos de bioma em terra sem transpor canais ou trocar climas."""
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
import json, gzip
from margem import ler,DEST,ROOT
MIN_QUARTS=16   # 4 x 4 blocos por célula, 256 blocos por fragmento
CAVE=(20,25,29,46,55)
FIXED=(0,1,2,3,4,5,6,7,9,10,14,17,18,19,38,39,45)
COLD=(11,12,15,22,23,24,27)
def fragments(s):
    out=np.zeros(s.shape,bool)
    parts=0
    for i in np.unique(s):
        if i in FIXED:continue
        a,n=nd.label(s==i)
        sizes=np.bincount(a.ravel())
        small=(sizes<MIN_QUARTS)
        small[0]=False
        parts+=int(small.sum());out|=small[a]
    return parts,out
def apply():
    p=DEST/'quart.gz'
    q=ler(DEST,'quart')
    # A função de densidade original ainda usa o perfil v55.
    (DEST/'cave_profile.gz').write_bytes(p.read_bytes())
    s=q[31].copy()
    zone=ler(DEST,'zone')
    coast=np.isin(s,FIXED)
    cold=np.isin(s,COLD)
    before,small=fragments(s)
    # Some narrow tongues on isolated islands are legitimate. Grow from a stable
    # neighbour only, by shared faces, never from across a river or beach.
    old=s.copy()
    for turn in range(64):
        if not small.any():break
        votes=[]
        for i in np.unique(s[~coast]):
            seed=(s==i)&~small
            count=nd.convolve(seed.astype('u1'),np.array([[0,1,0],[1,0,1],[0,1,0]],'u1'),mode='constant')
            score=16*count+nd.uniform_filter(seed.astype('f'),size=5)
            score[(count==0)|(cold!=(i in COLD))]=0
            votes.append((i,score[small]))
        m=np.stack([v for i,v in votes])
        ok=m.max(0)>0
        if not ok.any():break
        j,i=np.where(small);s[j[ok],i[ok]]=np.array([a for a,b in votes])[m.argmax(0)[ok]]
        small[j[ok],i[ok]]=False
    # At the snow line extend the adjacent shore rather than putting a copse
    # between two beach cells. Do not import a forest onto a separate island.
    lab,n=nd.label(small)
    for k in range(1,n+1):
        pick=lab==k
        border=s[nd.binary_dilation(pick)&~pick]
        if cold[pick].all() and 10 in border:s[pick]=10
        elif 12 in border and (border==12).sum()>=2:s[pick]=12
        elif (ler(DEST,'plan')[1,2::4,2::4][pick]>0).all() and (border==5).all():s[pick]=5
    assert np.array_equal(np.unique(s),np.unique(old))
    assert not ((cold!=np.isin(s,COLD))&~small).any()
    assert np.array_equal(s[coast],old[coast])
    changed=s!=old
    for i in np.unique(s[changed]):
        z=zone[0,2::4,2::4]
        code=int(np.bincount(z[old==i]).argmax())
        pick=(changed&(s==i)).repeat(4,0).repeat(4,1)
        zone[0,pick]=code
    cave=np.isin(q,CAVE)
    assert not cave[31].any()
    vertical=int((np.any((q!=old)&~cave,axis=0)).sum())
    for k,a in enumerate(q):
        np.copyto(a,s,where=~cave[k])
    for key,arr in [('quart',q),('zone',zone)]:
        (DEST/(key+'.gz')).write_bytes(gzip.compress(arr.tobytes(),compresslevel=6,mtime=0))
    after,remain=fragments(s)
    report=dict(land_fragments_before=before,land_fragments_after=after,changed_quarts=int(changed.sum()),vertical_columns_before=vertical,independent_cells=int(remain.sum()),remaining_centres_xz=[[int(i*4-1022),int(j*4-1022)] for j,i in zip(*np.where(remain))])
    (ROOT/'results/biomas56.json').write_text(json.dumps(report,indent=1))
    print({k:v for k,v in report.items() if k!='remaining_centres_xz'})
if __name__=='__main__':
    import margem
    margem.aplicar()
    apply()
