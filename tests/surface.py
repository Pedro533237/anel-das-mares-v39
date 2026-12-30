from common import *
from scipy import ndimage as nd

def inspect(v,h,w):
    # v starts at y=0. No observed-block prefilter, even at Y=16 and Y=62.
    issues={n:np.zeros(h.shape,bool) for n in ('dry','spill','flow','bed_air')}
    for y in range(int(h.min()),int(w.max())+1):
        layer=v[y]
        want=(h<y)&(w>=y)
        issues['dry'] |= want&(layer==0)
        issues['flow'] |= want&(layer==3)
        issues['spill'] |= nd.binary_dilation(want&(layer==2))&(layer==0)
        issues['bed_air'] |= want&(layer==2)&(v[y-1]==0) if y>0 else False
    return issues

def check(path):
    world=World(path)
    h,w,near=plan()
    v=np.empty((72,2048,2048),'u1')
    top=np.empty((2048,2048),'i2')
    non_terrain={'snow','bamboo','bamboo_sapling','vine','short_grass','fern','large_fern','cactus','sugar_cane','dandelion','poppy','blue_orchid','allium','azure_bluet','red_tulip','orange_tulip','white_tulip','pink_tulip','oxeye_daisy','cornflower','lily_of_the_valley','wither_rose','sunflower','lilac','peony','dead_bush','brown_mushroom','red_mushroom','pink_petals','wildflowers','leaf_litter','moss_carpet','pale_moss_carpet','hanging_moss','bush','tall_dry_grass','short_dry_grass','kelp','seagrass','lily_pad','glow_lichen','sculk_vein','resin_clump','cave_vines','hanging_roots','cocoa'}
    land=np.array([bool(n) and not n.endswith(('_leaves','_log','_wood','_stem','_hyphae','_mushroom_block','_vine','_grass','_flower','_sapling','_bush')) and n not in non_terrain for n in world.name])&(world.cat==1)
    for j in range(-64,64):
        for i in range(-64,64):
            a=world.read(i,j)[0]
            r=np.s_[1024+16*j:1040+16*j,1024+16*i:1040+16*i]
            v[:,r[0],r[1]]=world.cat[a[64:136]]
            top[r]=319-np.argmax(land[a[::-1]],axis=0)
    if np.max(v)==255:raise ValueError('unknown state')
    issues=inspect(v,h,w)
    z,x=np.indices(h.shape,sparse=True)
    topfluid=v[w,z,x]
    issues['unfilled_surface']=(w>0)&~np.isin(topfluid,[2,4])
    # Regional discontinuities in the residual, not a simple slope threshold.
    seam=np.zeros_like(w,bool)
    residual=top-h
    for i in (512,1024,1536):
        for q in (0,1):
            t,r,b=[a.T if q else a for a in (residual,seam,w)]
            bad=(abs(t[i]-t[i-1])>=12)&(b[i]==0)&(b[i-1]==0)
            runs,count=nd.label(bad)
            r[i]|=bad&(np.bincount(runs)[runs]>=8)
    issues['seam']=seam
    drops=(h-top>=12)&(w==0)
    res=dict(columns=h.size,planned=int((w>0).sum()),height_errors=world.heights(),drops_ge12=int(drops.sum()),exactly12=int(((h-top==12)&(w==0)).sum()))
    for name,mask in issues.items():
        j,i=np.where(mask)
        res[name]={'count':len(i),'first_xz':np.column_stack([i-1024,j-1024])[:6].tolist()}
    np.savez_compressed(Path(path)/'issues.npz',**issues,top=top)
    write(sys.argv[2],res,any(a.any() for a in issues.values()) or res['height_errors'])
if __name__=='__main__':check(sys.argv[1])
