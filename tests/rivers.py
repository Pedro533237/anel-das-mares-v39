"""Read the generated water surface within the designed river footprint."""
from common import *
from collections import Counter
from scipy.ndimage import label
def main(path,out):
    d=World(path)
    h,w,_=plan()
    terrain=np.frombuffer(gzip.open(root/'resources/anel/zone.gz').read(),'u1').reshape(2,2048,2048)[0]
    lookup=json.loads((root/'inputs/lut').read_text())[1]
    counts={}
    fails=0
    for kind in ('river','frozen_river'):
        mask=(terrain==lookup[kind])&(w>0)
        blocks=Counter()
        reach=mask.copy()
        dry=water_high=waterline=0
        for j,i in zip(*np.where(mask.reshape(128,16,128,16).any(axis=(1,3)))):
            r=np.s_[j*16:j*16+16,i*16:i*16+16]
            a=d.read(i-64,j-64)[0]
            b=a[126][mask[r]]
            c=d.cat[b]
            reach[r][mask[r]]=np.isin(c,[2,4])
            dry+=int((c==0).sum())
            waterline+=int(np.isin(c,[2,4]).sum())
            water_high+=int((d.cat[a[127][mask[r]]]==2).sum())
            blocks.update(d.name[b[c==1]])
        before=label(mask)[1];after=label(reach)[1]
        fails+=int(after!=before)
        counts[kind]=dict(components_planned=before,components_observed=after,planned=int(mask.sum()),source_or_ice_y62=waterline,air_y62=dry,water_y63=water_high,solid_at_y62=dict(blocks))
        fails+=dry+water_high
    write(out,counts,fails)
if __name__=='__main__':main(*sys.argv[1:])
