"""Metrics for the whole square, including cross-region adjacencies."""
from common import *
from scipy import ndimage as nd
# Tolerances for the same seed, not vanilla constants.
MAX_PROFILE_MAE=.025
MAX_LARGEST_FRACTION_DELTA=.16
MAX_EXPOSURE_DELTA=.035
LOW,HIGH=-54,45
def measure(path,output):
    w=World(path)
    flags=w.cat.copy()
    flags[np.array([n.endswith('_ore') for n in w.name])]=5
    v=np.empty((HIGH-LOW+1,2048,2048),'u1')
    for j in range(-64,64):
        for i in range(-64,64):
            a=w.read(i,j)[0]
            v[:,1024+16*j:1040+16*j,1024+16*i:1040+16*i]=flags[a[LOW+64:HIGH+65]]
    if np.max(v)==255:raise ValueError('unknown state')
    air=v==0
    profile=air.sum((1,2))
    ores=exposed=0
    for y in range(1,len(v)-1):
        # Exclude only the 1-block outer boundary where neighbours are unavailable.
        z,x=np.nonzero(v[y,1:-1,1:-1]==5)
        x+=1;z+=1
        ores+=len(x)
        exposed+=int(np.count_nonzero(air[y-1,z,x]|air[y+1,z,x]|air[y,z-1,x]|air[y,z+1,x]|air[y,z,x-1]|air[y,z,x+1]))
    del v
    walk=air[1:]&air[:-1]
    del air
    label,num=nd.label(walk)
    counts=np.zeros(num+1,'i8')
    for layer in label:counts+=np.bincount(layer.ravel(),minlength=num+1)
    counts=counts[1:]
    if not len(counts) or not ores:raise ValueError('empty cave sample')
    report=dict(low=LOW,high=HIGH,air=profile.tolist(),air_fraction=float(profile.mean()/2048**2),components=num,largest=sorted(counts.tolist(),reverse=True)[:10],largest_share=float(counts.max()/counts.sum()),ore=ores,exposed=exposed,exposure=exposed/ores,height_errors=w.heights())
    Path(output).write_text(json.dumps(report,indent=1))
    print({k:v for k,v in report.items() if k!='air'})
    return report
if __name__=='__main__':
    if sys.argv[1]=='measure':
        sys.exit(int(bool(measure(*sys.argv[2:])['height_errors'])))
    ref,custom=[json.loads(Path(p).read_text()) for p in sys.argv[1:3]]
    diff=np.abs(np.array(ref['air'])-custom['air'])/2048**2
    metrics={'profile_mae':(float(diff.mean()),MAX_PROFILE_MAE),'largest_share_delta':(abs(custom['largest_share']-ref['largest_share']),MAX_LARGEST_FRACTION_DELTA),'exposure_delta':(abs(custom['exposure']-ref['exposure']),MAX_EXPOSURE_DELTA)}
    write(sys.argv[3],metrics,any(d>limit for d,limit in metrics.values()) or ref['height_errors'] or custom['height_errors'])
