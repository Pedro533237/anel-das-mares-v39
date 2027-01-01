"""Check square limits and every sampled outside sea column. Compare to an independent seed control."""
from common import *
import csv
from collections import Counter
def check(path, vanilla, report):
    d=World(path)
    ref=World(vanilla)
    coords=cells([tuple(map(int,a.split(','))) for a in (root/'sea-areas.txt').read_text().split()])
    wet=Counter()
    bad=quarts=total=changes=changed=0
    compare=Path(report).with_suffix('.csv.gz')
    names=dict((int(i),n) for i,n in map(str.split,(d.d/'biomes.txt').read_text().splitlines()))
    with gzip.open(compare,'wt') as f:
        rows=csv.writer(f)
        rows.writerow(['x','y','z','mod_state_id','vanilla_state_id'])
        for i,j in sorted(coords):
            a,b=d.read(i,j)
            z,x=np.indices((16,16));z+=j*16;x+=i*16
            mask=(np.maximum(abs(x),abs(z))<=2040)&((x<-1024)|(x>=1024)|(z<-1024)|(z>=1024))
            wet.update(d.name[a[126][mask]])
            bad+=int(np.count_nonzero(mask&np.isin(d.cat[a[126]],[0,3])))
            if mask.any():
                for k,l in zip(*np.where(mask[2::4,2::4])):
                    if not names[int(b[31,k,l])].endswith('ocean'):bad+=1
            if max(i,-i-1,j,-j-1)<136:continue
            u,v=ref.read(i,j)
            total+=1
            quarts+=int(np.count_nonzero(b!=v))
            changes+=int(np.count_nonzero(a!=u))
            changed+=int(np.any(a!=u))
            for y,z,x in zip(*np.where(a!=u)):
                rows.writerow([16*i+x,y-64,16*j+z,a[y,z,x],u[y,z,x]])
    errors=d.heights()
    result=dict(chunks=len(coords),sea_columns=sum(wet.values()),at_62=wet,sea_errors=bad,height_errors=errors,
        vanilla_chunks=total,changed_biomes=quarts,changed_blocks=changes,changed_chunks=changed)
    # Features can vary with scheduling. Report every change. --strict also requires exact block identity.
    write(report,result,errors or bad or quarts or total!=60 or sum(wet.values())!=13729 or ('--strict' in sys.argv and changes))
if __name__=='__main__':check(*sys.argv[1:4])
