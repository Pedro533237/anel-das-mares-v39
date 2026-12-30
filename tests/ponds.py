"""Measure every column of the four lagoons on the actual generated world."""
from common import *
from scipy.ndimage import label
def main(path,out):
    d=World(path)
    h,w,near=plan()
    water,components=label(w==62)
    found=set()
    data=[]
    for x,z in [(20,-55),(-43,12),(52,40),(-310,508)]:
        name=water[1024+z,1024+x]
        if not name or name in found:raise ValueError('missing or merged pond')
        found.add(name)
        j,i=np.where(water==name)
        arr=d.region(int(i.min())-1024,int(j.min())-1024,int(i.max())-1024,int(j.max())-1024,51,75)
        values=d.cat[arr[:,j-j.min(),i-i.min()]]
        wet=np.isin(values,[2,4])
        level=75-np.argmax(wet[::-1],axis=0)
        bad=int(np.count_nonzero((level!=62)|~wet.any(axis=0)))
        data.append(dict(x=x,z=z,columns=len(j),wrong=bad,planned_depth=int(62-h[j,i].min()),water_top=np.unique(level).tolist()))
    write(out,data,any(a['wrong'] for a in data))
if __name__=='__main__':main(*sys.argv[1:])
