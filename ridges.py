"""Precompute small approach volumes and local relief using absolute world coordinates."""
import numpy as np, gzip,json
from scipy import ndimage as nd
from pathlib import Path
ROOT=Path(__file__).resolve().parent
RADIUS=1.84
RISE=20
def peaks(h,bm,guard,noise,smooth):
    # Warped intersecting rock ridges. Preserve feet, structures and the coastline.
    mask=bm==17
    dist=nd.distance_transform_edt(mask)
    weight=smooth((dist-1)/12)*smooth((h-73)/24)*(1-guard/255.)
    for name,x,z,boxes in json.loads((ROOT/'inputs/structures45.json').read_text()):
        for x0,y0,z0,x1,y1,z1 in boxes:
            if y1<40:continue
            X,Z=np.ogrid[max(0,x0+1000):min(2048,x1+1049),max(0,z0+1000):min(2048,z1+1049)]
            if X.size==0 or Z.size==0:continue
            d=np.hypot(np.maximum(0,np.maximum(x0+1024-X,X-1024-x1)),np.maximum(0,np.maximum(z0+1024-Z,Z-1024-z1)))
            weight[Z,X]*=smooth((d-6)/17)
    z,x=np.where(weight>0)
    def n(s,k):return noise(s,4120+k)[z,x]
    dx=x+6*n(22,1)+1.4*n(7,2)
    dz=z+5*n(19,3)+1.2*n(8,4)
    # The high points of each massif form a broken spine with saddles.
    angle=.61+.6*n(68,5)
    u=(dx-x)*np.cos(angle)+(dz-z)*np.sin(angle)
    p=nd.map_coordinates(noise(19,4126),[dz,dx],order=1)
    q=nd.map_coordinates(noise(11,4127),[dz,dx],order=1)
    spine=np.exp(-1.6*np.abs(.78*p+.22*q))
    crag=np.exp(-1.5*np.abs(q))
    shoulder=(nd.gaussian_filter(h.astype('f'),5)[z,x]-h[z,x])*.41
    height=h.astype('f')
    height[z,x]+=weight[z,x]*(RISE*spine+6*crag+2.1*n(6,8)-3.3+shoulder+.3*u)
    blurred=nd.gaussian_filter(height,.96)
    height[z,x]=.35*height[z,x]+.65*blurred[z,x]
    # Avoid isolated stone needles from the short wavelengths.
    for _ in range(2):
        cap=nd.minimum_filter(height,size=3)+4.2
        height[z,x]=np.maximum(h[z,x]-6,np.minimum(cap[z,x],height[z,x]))
    return np.rint(height).astype('i2')
def mouths(h,w):
    data=np.zeros((3,2048,2048),'u1')
    paths=json.loads((ROOT/'inputs/entrances.json').read_text())
    assert len(set(tuple(v['entry'])for v in paths))==len(paths)==16
    for k,v in enumerate(paths):
        x,y,z=v['entry'];X,Y,Z=v['cave']
        assert h[z+1024,x+1024]==y-1
        dx,dz=X-x,Z-z
        length=np.hypot(dx,dz)
        for a in range(min(x,X)-8,max(x,X)+9):
            for b in range(min(z,Z)-8,max(z,Z)+9):
                t=((a-x)*dx+(b-z)*dz)/length**2
                u=np.clip(t,0,1)
                cross=((b-z)*dx-(a-x)*dz)/length-v['bend']*np.sin(np.pi*u)
                d=np.hypot(cross,max(0,-length*t-1,length*(t-1)))
                r=RADIUS+.26*np.sin(8*u+k)+.17*np.cos(17*u+k)+.31*(1-u)**4
                if d>r+2:continue
                j,i=b+1024,a+1024
                assert not w[j,i]
                if t<.45:data[2,j,i]=1
                if d>r:continue
                floor=round(y+u*(Y-y))
                roof=floor+max(1,round((2.73+.41*np.cos(10*u+k))*np.sqrt(max(0,1-(d/r)**2))-.12))
                if d<=.79:roof=max(floor+2,roof)
                data[0,j,i]=floor
                data[1,j,i]=roof
    with gzip.GzipFile(ROOT/'resources/anel/access.gz','wb',mtime=0) as f:f.write(data.tobytes())
