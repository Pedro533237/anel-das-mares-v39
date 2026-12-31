"""Check for near-vertical walls spanning a chunk at the two ends of the blend."""
from common import *
def check(path,out):
    d=World(path)
    ground=np.isin(d.name,['grass_block','dirt','podzol','coarse_dirt','rooted_dirt','stone','sand','sandstone','gravel','snow_block','mud','granite','andesite','diorite','mycelium','clay','deepslate','terracotta','red_sand','red_sandstone','calcite','tuff','packed_ice','ice','water'])
    rows={};failed=False
    for vertical in [False,True]:
        for sign in [-1,1]:
            edge=1023 if sign>0 else -1024
            first,last=sorted([edge-15*sign,edge+160*sign])
            a=d.region(*((-16,first,31,last) if vertical else (first,-16,last,31)),0,319)
            t=319-np.argmax(ground[a][::-1],axis=0)
            if vertical:t=t.T
            if sign<0:t=t[:,::-1]
            heights=np.abs(np.diff(t.astype(int),axis=1))
            longest=0
            for column in heights.T:
                bounds=np.flatnonzero(np.r_[True,column<12,True])
                longest=max(longest,int(np.diff(bounds).max())-1)
            failed|=longest>=8
            rows[('Z' if vertical else 'X')+str(sign)]={'median_by_distance_minus15_to_160':np.median(t,axis=0).tolist(),'max_run_jump_ge12':longest,'median_jump_at_0_and_128':np.median(heights[:,[15,143]],axis=0).tolist()}
    write(out,rows,failed)
if __name__=='__main__':check(*sys.argv[1:])
