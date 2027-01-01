package anel;

import java.util.List;
import static anel.Plan.*;

/** Offshore columns in block coordinates. Never resize or resample the island atlas. */
public final class OuterOcean {
    public static final int LIMIT=2040, END=LIMIT+BLEND;
    private static final int JOIN=80;
    private static final ThreadLocal<Cache> CACHE=ThreadLocal.withInitial(Cache::new);
    private static final class Cache {
        final long[] keys=new long[1024];
        final int[] beds=new int[1024];
    }
    public static int distance(int x,int z){return Math.max(Math.abs(x),Math.abs(z));}
    public static int bed(int x,int z){
        int slot=(x&31)+((z&31)<<5);
        Cache c=CACHE.get();
        long key=((long)x<<32)|(z&0xffffffffL);
        if(c.keys[slot]==key && c.beds[slot]!=0)return c.beds[slot];
        int ex=edge(x), ez=edge(z);
        float t=smooth(Math.max(Math.abs(x-ex),Math.abs(z-ez))/(float)JOIN);
        float shelf=Relief.value3(x/153f,41,z/153f);
        float ridge=Relief.value3(x/61f,42,z/61f);
        float ripple=Relief.value3(x/19f,43,z/19f);
        float offshore=37f+12*shelf+6*ridge+2*ripple;
        int h0=h(index(ex,ez));
        int level=Math.round(h0+t*(offshore-h0));
        c.keys[slot]=key;
        return c.beds[slot]=level;
    }
    private static int id(String name){
        int n=List.of(NAMES).indexOf("minecraft:"+name);
        if(n<0)throw new IllegalStateException(name);
        return n;
    }
    private static final int COLD=id("cold_ocean"), D_COLD=id("deep_cold_ocean"),
        MILD=id("ocean"), D_MILD=id("deep_ocean"), WARM=id("warm_ocean"),
        LUKE=id("lukewarm_ocean"), D_LUKE=id("deep_lukewarm_ocean"),
        ICE=id("frozen_ocean"), D_ICE=id("deep_frozen_ocean");

    // Use the same winding climate boundary through the water column.
    static int biome(int x,int z,int edgeId){
        int r=distance(x,z);
        float meander=Relief.value3(x/94f,45,z/94f);
        if(r>=END || r>LIMIT+BLEND*(.49f+.23f*meander))return -1;
        if(r<HALF+44+32*meander)return edgeId;
        float climate=z+.24f*x+240*Relief.value3(x/314f,46,z/314f)+60*meander;
        boolean deep=bed(x,z)<40;
        if(climate< -1520)return deep?D_ICE:ICE;
        if(climate< -630)return deep?D_COLD:COLD;
        if(climate<480)return deep?D_MILD:MILD;
        if(climate>1060&&!deep)return WARM;
        return deep?D_LUKE:LUKE;
    }
}
