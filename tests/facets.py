"""Count vertical, 5x5 flat solid/air interfaces. Include structures, count overlapping windows."""
from common import *
def measure(world,out):
    d=World(world)
    def count(a,totals):
        solid=a==1
        air=a==0
        for f in (solid[:-1]&air[1:],solid[1:]&air[:-1]):
            bits=np.zeros((*f.shape[:2],16),'u1')
            bits[:,:,:13]=np.packbits(f,axis=2,bitorder='little')
            bits=bits.view('<u8')
            total=np.bitwise_count(bits).sum()
            lo=bits[:,:,0];hi=bits[:,:,1]
            t=bits.copy()
            for n in (1,2,3,4):
                t[:,:,0]&=(lo>>n)|(hi<<(64-n))
                t[:,:,1]&=hi>>n
            inside=t[:,:-4].copy()
            for n in (1,2,3,4):inside&=t[:,n:n+inside.shape[1]]
            totals+=np.array([total,np.bitwise_count(inside).sum()],dtype=np.int64)
    def scan(x0,z0,x1,z1):
        res=np.zeros(2,'i8')
        for z in range(z0,z1,128):
            e=min(z+128,z1)
            chunk=d.cat[d.region(x0,z,x1-1,min(e+3,z1-1),-54,45)]
            count(chunk[:,:e-z+1].transpose(1,2,0),res)
            count(chunk.transpose(2,1,0),res)
        return {'faces':int(res[0]),'windows':int(res[1]),'per_million':round(float(1e6*res[1]/res[0]),2)}
    report={'all':scan(-1024,-1024,1024,1024),'city_area':scan(-390,-610,-170,-412)}
    Path(out).write_text(json.dumps(report,indent=1))
    print(report)
if __name__=='__main__':measure(*sys.argv[1:])
