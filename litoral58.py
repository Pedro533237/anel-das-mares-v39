"""Continuidade das terras áridas até o mar. Limites em células de 4 blocos."""
import numpy as np
from biomas56 import CAVE
from scipy import ndimage as nd

def aplicar(h,w,q,zone):
    s=q[31].copy()
    z,x=np.mgrid[-1022:1024:4,-1022:1024:4]
    # Segue a baía a partir do sopé da serra sem avançar sobre a mata do interior.
    limite=np.interp(x,[60,322,400,490,530,582,640,696],[744,744,588,510,465,454,434,416])
    limite+=4*np.sin(x/15)+2*np.cos(x/6)
    alvo=(z<860)&(x>50)&(x<710)&(z>=limite)&~((x>475)&(z>765))
    # A faixa sul fica entre a savana e o mar. Mantém a ilha afastada.
    faixa=alvo & np.isin(s,[7,42,47])
    assert {42,47}<=set(s[faixa])
    # Evita uma ponta isolada de selva cortada pela nova divisa.
    for k in [42,47]:
        a,n=nd.label((s==k)&~faixa)
        residual=(a>0)&(np.bincount(a.ravel())[a]<16)&nd.binary_dilation(faixa)
        faixa |= np.isin(a,np.unique(a[residual]))
    assert not (faixa & ~alvo & (z<410)).any()
    for layer in q:
        layer[faixa & ~np.isin(layer,CAVE)]=49
    land=faixa.repeat(4,0).repeat(4,1)&(w==0)
    zone[0,land]=31
    # O jogo desloca a seleção de bioma junto à água em alguns blocos.
    # Usar areia vermelha também na última fileira seca do litoral.
    costa=nd.binary_dilation(land,iterations=6)&(w==0)&(h<=68)
    costa &= nd.binary_dilation(w>0,iterations=5)
    zone[0,costa]=53
    assert not np.any(np.isin(q[31],[42,47,7])&alvo)
    assert (q[31,(-222+1024)//4,(-486+1024)//4]==40)
    return faixa
