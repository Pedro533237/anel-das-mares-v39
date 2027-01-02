"""Córregos de planície inundável. Calculados uma vez, em coordenadas globais."""
from margem import ROOT,DEST,ler,suave
import numpy as np, gzip,json
from scipy import ndimage as nd
from scipy.interpolate import CubicSpline
SEA=62
WINDOW=np.s_[1024-320:1024-50,1024+210:1024+785]
# X, Z, raio local. Os braços estreitam na ponta e alargam nas curvas.
PATHS=[
[(279,-214,3.6),(289,-199,2.4),(301,-207,3.3),(313,-199,2.5),(317,-185,2.6),(333,-184,2.1),(348,-197,4.7),(362,-201,2.7),(370,-209,2),(387,-202,3),(399,-202,2.1),(419,-205,2.5),(432,-191,4),(451,-185,2.2),(457,-175,3.9)],
[(289,-199,2),(292,-189,1.9),(289,-179,3.3),(298,-173,2.1),(317,-185,2.5)],
[(344,-194,2.3),(340,-209,1.7),(329,-215,3.3),(334,-221,1.4)],
[(370,-209,2),(383,-213,2.6),(405,-212,1.8),(417,-219,4.1),(430,-214,1.8)],
[(432,-191,2),(425,-182,1.8),(435,-172,3.4)],
[(555,-216,2.8),(564,-223,1.8),(579,-220,2.6),(590,-232,2.1),(598,-249,4),(594,-260,2.2),(608,-267,3.1),(615,-280,1.6)],
[(598,-249,2.3),(607,-242,1.7),(620,-248,3.4),(631,-240,2.2)],
[(582,-223,2),(582,-208,2.6),(594,-203,1.5),(611,-209,2.2),(622,-196,4.1),(635,-200,2),(644,-214,2.5),(639,-228,1.9),(625,-233,2)],
[(622,-196,2.6),(616,-186,1.7),(622,-176,3.2),(611,-162,1.9)],
[(667,-242,2),(678,-252,2.4),(697,-248,1.8),(705,-259,3.8),(715,-249,2.5),(710,-229,2.1),(721,-219,3.4),(716,-205,1.8)],
[(710,-229,2),(700,-223,1.9),(687,-229,3),(679,-221,2),(665,-222,2.6)],
[(671,-165,2.4),(688,-161,3.5),(702,-168,1.7),(716,-158,3.2),(708,-146,2),(716,-135,2.7)],
[(630,-120,1.9),(649,-116,2.8),(657,-104,2),(674,-107,3.7),(680,-119,1.7),(697,-114,2.5),(715,-125,2.3)],
[(657,-104,2),(643,-102,1.9),(639,-92,3.5)]]
def generate(base):
    out=base.copy()
    h,w,guard=out[:,WINDOW[0],WINDOW[1]]
    s=ler(ROOT/'inputs/v57','quart')[31].repeat(4,0).repeat(4,1)[WINDOW]
    ok=np.isin(s,[38,39])&(w==0)
    z,x=np.mgrid[-320:-50,210:785]
    # Distância ao eixo com raio interpolado e irregularidade suave das margens.
    field=np.full(h.shape,-100.)
    for points in PATHS:
        t=np.r_[0,np.cumsum(np.hypot(*np.diff(np.array(points)[:,:2],axis=0).T))]
        for a,b,r in CubicSpline(t,points,bc_type='natural')(np.arange(0,t[-1],.35)):
            j,i=int(b)+320,int(a)-210
            box=np.s_[j-9:j+10,i-9:i+10]
            field[box]=np.maximum(field[box],r-np.hypot(x[box]-a,z[box]-b))
    field+=.33*np.sin(x*.57+z*.36)+.29*np.cos(z*.82-x*.38)+.17*np.sin(x*1.31-z)
    add=ok&(field>=0)
    dist=nd.distance_transform_edt(~add)
    depth=1+(field>1.55).astype(int)+(field>3.5).astype(int)
    bank=SEA+np.rint(.45*dist+.28+.25*np.sin(x/4+z/9))
    change=ok&(dist<9)
    rim=np.rint(h-suave((9-dist)/6)*np.maximum(0,h-bank))
    edge=suave((nd.distance_transform_edt(ok)-1)/5)
    h[change]=np.rint(h-edge*(h-rim))[change]
    h[add]=SEA-depth[add]
    w[add]=SEA
    guard[:]=np.maximum(guard,np.rint(255*(1-suave((dist-3)/18))))
    return out
def check(base,out):
    h,w,g=out.astype('i2')
    a,b,c=base.astype('i2')
    extra=(w>b)
    change=h!=a
    assert np.all(w>=b) and np.all(g>=c) and (g[extra]==255).all()
    assert np.all(extra<=change) and not (change&(b>0)).any()
    s=ler(ROOT/'inputs/v57','quart')[31].repeat(4,0).repeat(4,1)
    assert np.isin(s[change],[38,39]).all()
    assert not np.any(change & (ler(DEST,'access')[0]>0))
    for kind,_,_,boxes in json.loads((ROOT/'inputs/structures.json').read_text()):
        for x,y,z,X,Y,Z in boxes:
            if Y>=40 and 0<x<1024 and -1024<z<0:
                assert not change[z+1020:Z+1029,x+1020:X+1029].any(),kind
    assert np.isin(h[extra],[59,60,61]).all() and (w[extra]==SEA).all()
    mask=nd.label(w>0,np.ones((3,3)))[0]
    ocean=mask==mask[1024,1224]
    assert not (extra&ocean).any() and not ocean[0,0]
    assert (ocean== (lambda v:v==v[1024,1224])(nd.label(b>0,np.ones((3,3)))[0])).all()
    dist=nd.distance_transform_edt(~ocean)[extra].min()
    assert dist>20,dist
    for axis in (0,1):
        adjacent=np.take(change,range(2047),axis=axis)|np.take(change,range(1,2048),axis=axis)
        assert abs(np.diff(h,axis=axis))[adjacent].max()<=4
    report=dict(swamp=int((extra&(s==38)).sum()),mangrove=int((extra&(s==39)).sum()),min_distance_to_central_water=float(dist),depths=np.bincount(SEA-h[extra]).tolist(),ocean_unchanged=True)
    assert min(report['swamp'],report['mangrove'])>500
    print(report)
    return report
if __name__=='__main__':
    base=ler(ROOT/'inputs','plan56')
    current=ler(DEST,'plan')
    out=generate(base)
    assert np.array_equal(current,base) or np.array_equal(current,out)
    report=check(base,out)
    (ROOT/'results/banhado57.json').write_text(json.dumps(report,indent=2))
    (DEST/'plan.gz').write_bytes(gzip.compress(out.tobytes(),compresslevel=6,mtime=0))
