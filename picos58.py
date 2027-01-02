"""Picos e contrafortes. São alterados apenas o relevo e os biomas das cristas."""
from margem import ler,ROOT,DEST,suave
from biomas56 import CAVE,fragments
import numpy as np, gzip,json
from scipy import ndimage as nd
BASE57=ROOT/'inputs/v57'
# Eixos das cristas em X,Z,Y com raio de queda lateral. O vale entre elas fica livre.
RIDGES=[
 ('taiga',(-576,-288,-404,-136),[
 [(-531,-215,103,28),(-511,-209,125,36),(-493,-202,145,46),(-475,-191,122,38),(-452,-188,94,31)],
 [(-503,-209,122,31),(-511,-194,114,35),(-509,-177,91,25)]]),
 ('colina',(-424,-220,-300,-92),[
 [(-393,-179,92,29),(-379,-169,113,39),(-360,-159,124,43),(-351,-145,107,32),(-338,-139,87,22)]]),
 ('selva', (264,148,480,340),[
 [(323,286,97,36),(345,275,126,50),(362,262,165,64),(371,245,154,58),(365,221,116,48),(373,198,93,26)],
 [(361,260,151,47),(384,274,129,45),(399,297,99,34)],
 [(332,237,92,30),(350,243,120,43),(368,247,143,40)]]),
 ('selva_oeste',(348,140,504,304),[
 [(401,213,108,39),(418,223,141,44),(430,235,151,49),(444,244,127,41),(451,263,94,30)]]),
 ('bambu',(432,200,668,408),[
 [(495,260,97,31),(512,285,138,48),(531,294,163,56),(548,307,184,65),(564,313,158,60),(580,330,145,56),(592,355,100,40)],
 [(548,307,166,55),(529,324,148,49),(528,346,112,38),(515,358,91,26)],
 [(561,315,154,44),(578,306,136,48),(599,294,98,32)]]),
 ('selva_leste',(616,92,780,280),[
 [(669,153,96,29),(687,181,134,43),(694,198,162,54),(702,206,155,52),(697,225,128,43),(708,239,94,28)],
 [(699,204,140,41),(714,198,121,33),(726,185,102,26)]])]
def build():
    data=ler(BASE57,'plan')
    h,w,_=data
    q=ler(BASE57,'quart')
    s=q[31].copy()
    zone=ler(BASE57,'zone')
    protected=np.any(ler(DEST,'access')>0,axis=0)
    for _,_,_,boxes in json.loads((ROOT/'inputs/structures.json').read_text()):
        for x,y,z,X,Y,Z in boxes:
            if Y>=40 and -1024<=x<=X<1024 and -1024<=z<=Z<1024:
                protected[z+1024:Z+1025,x+1024:X+1025]=True
    initial=h.copy()
    for seed,(name,(x0,z0,x1,z1),lines) in enumerate(RIDGES,26427022):
        sl=np.s_[1024+z0:1024+z1,1024+x0:1024+x1]
        z,x=np.mgrid[z0:z1,x0:x1]
        base=initial[sl].astype(float)
        rng=np.random.default_rng(seed)
        def noise(k):
            ar=rng.normal(size=(int((z1-z0)/k)+6,int((x1-x0)/k)+6))
            return nd.map_coordinates(ar,[(z-z0)/k+2,(x-x0)/k+2],order=3)
        u=x+2.7*noise(16)+.95*noise(6)
        v=z+2.7*noise(17)+.95*noise(7)
        height=np.zeros_like(u)
        for line in lines:
            for (a,b,y,r),(A,B,Y,R) in zip(line,line[1:]):
                t=np.clip(((u-a)*(A-a)+(v-b)*(B-b))/((A-a)**2+(B-b)**2),0,1)
                d=np.hypot(u-a-t*(A-a),v-b-t*(B-b))/(r+t*(R-r))
                summit=y+(Y-y)*t
                body=72+(summit-72)*np.maximum(0,1-d**1.34)**1.36
                height=np.maximum(height,body)
        detail=4.1*noise(15)+3.5*(.58-abs(noise(8)))+1.35*noise(4)+.6*noise(2.7)
        margin=nd.distance_transform_edt(np.pad((w[sl]==0)&~protected[sl],1))[1:-1,1:-1]
        weight=suave((margin-9)/24)*suave((height-74)/15)
        rise=nd.gaussian_filter(np.maximum(0,height+detail-base),1.04)
        top=base+weight*rise
        for _ in range(64):
            top=np.maximum(base,np.minimum(top,nd.minimum_filter(top,footprint=nd.generate_binary_structure(2,1))+2.65))
        h[sl]=np.maximum(h[sl],np.rint(top))
    # Unir as novas áreas rochosas ao topo. Preservar a faixa de cascalho B09.
    changed=h>initial
    candidates=nd.gaussian_filter(h.astype('f'),2.2)[2::4,2::4]>np.where(np.isin(s,[30,32,40]),104,113)
    caps=candidates & changed[2::4,2::4] & np.isin(s,[13,21,30,31,32,34,35,40,41,42,47,48])
    lab,_=nd.label(caps|(s==33))
    caps &= np.bincount(lab.ravel())[lab]>=16
    s[caps]=33
    # Incorporar pontas isoladas pelo topo à floresta vizinha com maior fronteira.
    tiny=fragments(s)[1]&~fragments(q[31])[1]
    for b in [42,47,48]:
        lab,n=nd.label(tiny&(s==b))
        for k in range(1,n+1):
            cells=lab==k
            edge=nd.binary_dilation(cells)&~tiny&np.isin(s,[42,47,48])
            s[cells]=np.bincount(s[edge]).argmax() if edge.any() else 33
    changed_q=s!=q[31]
    for a in q:
        np.copyto(a,s,where=changed_q&~np.isin(a,CAVE))
    for b in [42,47,48]:
        m=(tiny&(s==b)).repeat(4,0).repeat(4,1)
        zone[0,m]=np.bincount(zone[0,2::4,2::4][(s==b)&~tiny]).argmax()
    caps=changed_q&(s==33)
    zone[0,caps.repeat(4,0).repeat(4,1)]=17
    assert not np.any(changed&(protected|(w>0)))
    assert np.max(np.abs(np.diff(h.astype(int),axis=0))[changed[:-1]])<=4
    assert np.max(np.abs(np.diff(h.astype(int),axis=1))[changed[:,:-1]])<=4
    from litoral58 import aplicar
    aplicar(h,w,q,zone)
    s=q[31]
    assert fragments(s)[0]<=8,fragments(s)[0]
    assert s[(-222+1024)//4,(-486+1024)//4]==40
    return dict(plan=data,quart=q,zone=zone)
def results(out):
    h=out['plan'][0]
    old=ler(BASE57,'plan')[0]
    report={}
    for name,_,lines in RIDGES:
        cx,cz,_,_=max(lines[0],key=lambda p:p[2])
        sl=np.s_[cz+1004:cz+1045,cx+1004:cx+1045]
        j,i=np.unravel_index(h[sl].argmax(),h[sl].shape)
        x,z=int(i+cx-20),int(j+cz-20)
        assert out['quart'][31,(z+1024)//4,(x+1024)//4]==33,(name,x,z)
        report[name]=dict(x=x,z=z,previous_max=int(old[sl].max()),y=int(h[sl].max()))
    return report
if __name__=='__main__':
    out=build()
    info=results(out)
    print(info)
    for k,a in out.items():
        (DEST/(k+'.gz')).write_bytes(gzip.compress(a.tobytes(),compresslevel=6,mtime=0))
    (ROOT/'results/picos58.json').write_text(json.dumps(info,indent=2))
