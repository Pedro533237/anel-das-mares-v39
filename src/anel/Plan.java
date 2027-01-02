package anel;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import java.io.*;
import java.util.*;
import java.util.zip.GZIPInputStream;
import net.minecraft.core.Holder;
import net.minecraft.world.level.biome.*;

public final class Plan {
    public static final long SEED=26427022L;
    public static final int SIDE=2048, HALF=1024, BLEND=128, GUARD=5;
    private static final int SIZE=SIDE*SIDE;
    private static final byte[] ZONE=bytes("zone.gz",2*SIZE);
    private static final byte[] SKIN=bytes("foothills.gz",SIZE);
    public static int skin(int i){return SKIN[i];}
    private static final byte[] SHAFTS=bytes("shafts.gz",SIZE);
    public static float shaft(int i){return (SHAFTS[i]&255)/255f;}
    private static final byte[] ACCESS=bytes("access.gz",3*SIZE);
    public static int feet(int i){return ACCESS[i]&255;}
    public static int roof(int i){return ACCESS[SIZE+i]&255;}
    public static boolean approach(int i){return ACCESS[SIZE*2+i]!=0;}
    public static boolean stony(int i){return ZONE[i]==17;}
    public static float peak(int i){return (ZONE[i+SIZE]&255)/255f;}
    public static boolean redShore(int i){return ZONE[i]==53;}
    public static boolean beach(int i){return ZONE[i]==10||ZONE[i]==14||redShore(i);}
    public static boolean soil(BlockState b){return b.is(Blocks.DIRT)||b.is(Blocks.GRASS_BLOCK)||b.is(Blocks.PODZOL)||b.is(Blocks.ROOTED_DIRT)||b.is(Blocks.COARSE_DIRT);}
    public static BlockState shore(int i,int y){
        if(redShore(i))return (y<h(i)-1?Blocks.RED_SANDSTONE:Blocks.RED_SAND).defaultBlockState();
        return (coldBeach(i)?(y>=h(i)-1?Blocks.GRAVEL:Blocks.STONE):(y<h(i)-2?Blocks.SANDSTONE:Blocks.SAND)).defaultBlockState();}
    public static boolean coldBeach(int i){return ZONE[i]==10;}
    public static boolean jungle(int i){return ZONE[i]==32||ZONE[i]==33||ZONE[i]==50;}
    public static boolean ocean(int i){int b=ZONE[i];return water(i)>0&&(b==12||b>=23&&b<=28||b==37||b==38);}
    public static float smooth(float t){t=Math.clamp(t,0f,1f);return t*t*(3-2*t);}
    public static float chance(int x,int z){return hash2(x,z)*.5f+.5f;}
    public static final byte[] DATA=bytes("plan.gz",3*SIZE);
    private static final byte[] SMOOTH_H=blurHeight(blurHeight(DATA,SIDE,6),SIDE,6);
    private static final byte[] PROFILE=bytes("cave_profile.gz",96*512*512);
    private static final byte[] BIOMES=bytes("quart.gz",96*512*512);
    public static final String[] NAMES=lines("names.txt");
    public static final int MIN_WATER_BED, MAX_WATER;
    private static final int[] ENTRANCE_WEIGHT;
    private static final float[] CAVE_TRIM;
    private static final byte[] ENTRANCE_MASK;
    static {
        int lo=255,hi=0;
        for(int i=0;i<SIZE;i++){
            int w=water(i);
            if(w>0){
                lo=Math.min(lo,h(i));
                hi=Math.max(hi,w);
            }
        }
        MIN_WATER_BED=lo;
        MAX_WATER=hi;
        ENTRANCE_WEIGHT=new int[NAMES.length];
        CAVE_TRIM=new float[NAMES.length];
        for(int id=0;id<NAMES.length;id++){
            String name=NAMES[id];
            ENTRANCE_WEIGHT[id]=entranceWeightForBiome(name);
            CAVE_TRIM[id]=caveTrimForBiome(name);
        }
        ENTRANCE_MASK=loadOrBuildEntranceMask();
    }
    private static int entranceWeightForBiome(String id){
        return switch(id){
            // No surface cave mouths or ravines in water, spawn island, beaches, or swamps
            case "minecraft:ocean","minecraft:deep_ocean","minecraft:cold_ocean","minecraft:deep_cold_ocean",
                 "minecraft:frozen_ocean","minecraft:deep_frozen_ocean","minecraft:lukewarm_ocean",
                 "minecraft:deep_lukewarm_ocean","minecraft:warm_ocean","minecraft:river","minecraft:frozen_river",
                 "minecraft:beach","minecraft:snowy_beach","minecraft:stony_shore",
                 "minecraft:mushroom_fields","minecraft:swamp","minecraft:mangrove_swamp" -> 0;
            // Dramatic alpine peaks & rocky ridges: clean natural entrances
            case "minecraft:frozen_peaks","minecraft:jagged_peaks","minecraft:stony_peaks" -> 255;
            case "minecraft:snowy_slopes","minecraft:windswept_hills","minecraft:windswept_gravelly_hills" -> 235;
            // Badlands & canyons: overhangs and clean hillside mouths
            case "minecraft:eroded_badlands","minecraft:badlands","minecraft:wooded_badlands",
                 "minecraft:windswept_savanna","minecraft:windswept_forest","minecraft:grove" -> 215;
            // Forests, jungles, cherry grove, pale garden: minimal natural hillside cave mouths
            case "minecraft:cherry_grove","minecraft:jungle","minecraft:bamboo_jungle","minecraft:sparse_jungle",
                 "minecraft:dark_forest","minecraft:pale_garden","minecraft:old_growth_pine_taiga",
                 "minecraft:old_growth_spruce_taiga","minecraft:snowy_taiga","minecraft:taiga" -> 185;
            case "minecraft:forest","minecraft:birch_forest","minecraft:old_growth_birch_forest",
                 "minecraft:flower_forest","minecraft:dappled_forest" -> 165;
            // Open plains, meadows, savannas, desert: sparse but discoverable cave openings
            case "minecraft:savanna_plateau","minecraft:meadow","minecraft:plains","minecraft:sunflower_plains",
                 "minecraft:savanna","minecraft:snowy_plains","minecraft:ice_spikes" -> 125;
            case "minecraft:desert" -> 95;
            default -> 0;
        };
    }
    private static float caveTrimForBiome(String id){
        // Positive trim shrinks oversized cavities so caves stay natural without mega-voids.
        return switch(id){
            // Underground cave biomes keep their distinct personality in Minecraft 26.4.1
            case "minecraft:deep_dark" -> 0.000f;       // Keep Ancient City halls intact
            case "minecraft:dripstone_caves" -> 0.022f; // Dramatic halls without endless voids
            case "minecraft:lush_caves" -> 0.028f;      // Cozy/medium mossy grottoes
            case "minecraft:sulfur_caves" -> 0.030f;    // Thermal chambers (26.4.1)
            case "minecraft:ice_caves" -> 0.032f;       // Glacial crystal chambers (26.4.1)
            // Keep stone solid under oceans, rivers, beaches, spawn island & swamps
            case "minecraft:ocean","minecraft:deep_ocean","minecraft:cold_ocean","minecraft:deep_cold_ocean",
                 "minecraft:frozen_ocean","minecraft:deep_frozen_ocean","minecraft:lukewarm_ocean",
                 "minecraft:deep_lukewarm_ocean","minecraft:warm_ocean","minecraft:river","minecraft:frozen_river",
                 "minecraft:beach","minecraft:snowy_beach","minecraft:stony_shore",
                 "minecraft:mushroom_fields","minecraft:swamp","minecraft:mangrove_swamp" -> 0.065f;
            // Standard surface land & mountain interiors: balanced without giant hollow caverns
            case "minecraft:frozen_peaks","minecraft:jagged_peaks","minecraft:stony_peaks",
                 "minecraft:snowy_slopes","minecraft:badlands","minecraft:eroded_badlands",
                 "minecraft:wooded_badlands" -> 0.034f;
            default -> 0.042f;
        };
    }
    private static byte[] loadOrBuildEntranceMask(){
        // Optional user-painted WorldPainter mask (512x512 raw 0..255 bytes gzipped, 1px = 4x4 blocks).
        var custom=Plan.class.getResourceAsStream("/anel/cave_mask.gz");
        if(custom!=null){
            try(var in=new GZIPInputStream(custom)){
                byte[] a=in.readNBytes(512*512);
                if(a.length==512*512&&in.read()==-1)return a;
            }catch(IOException ignored){}
        }
        // Default WorldPainter-style mask derived from surface biome, elevation, shoreline, and structures.
        int[] raw=new int[512*512];
        for(int qz=0;qz<512;qz++){
            int z=-HALF+qz*4+2;
            for(int qx=0;qx<512;qx++){
                int x=-HALF+qx*4+2;
                int i=index(x,z);
                int hv=h(i);
                if(water(i)>0||near(i)>0||hv<=65){
                    raw[qz*512+qx]=0;
                    continue;
                }
                int qy=Math.clamp((hv+64)>>2,0,95);
                int bid=PROFILE[((qy*512)+qz)*512+qx]&255;
                int w=ENTRANCE_WEIGHT[bid];
                if(w==0){raw[qz*512+qx]=0;continue;}
                // Elevation boost: higher hills/mountains invite entrances; flat lowlands stay clean
                float elev=Math.clamp((hv-64f)/18f,0f,1f);
                // Smooth organic brush patches (WorldPainter-like painted clusters, not uniform noise)
                float patch=0.5f+0.5f*(
                    noise2(x/110f,z/110f)*0.65f+
                    noise2(x/46f+13.7f,z/46f-9.3f)*0.35f
                );
                // Balanced threshold: minimal necessary cave entrances, discoverable across biomes
                float brush=Math.clamp((patch-0.24f)/0.40f,0f,1f);
                brush=brush*brush*(3f-2f*brush);
                float val=(w/255f)*(0.38f+0.62f*elev)*(w>=165?Math.max(0.40f,brush):brush);
                raw[qz*512+qx]=Math.clamp(Math.round(val*255f),0,255);
            }
        }
        // Protect surface structure footprints so ravines & cave mouths never slice through buildings
        for(String line:lines("starts.txt")){
            String[] a=line.split(" ");
            int sx=Integer.parseInt(a[0]),sz=Integer.parseInt(a[1]);
            String name=a[2];
            int rad=switch(name){
                case "mansion" -> 56;
                case "village_plains","village_taiga","village_snowy","village_desert","village_savanna" -> 52;
                case "pillager_outpost","desert_pyramid","jungle_pyramid" -> 32;
                case "igloo","swamp_hut","ruined_portal","ruined_portal_ocean",
                     "abandoned_camp_taiga","abandoned_camp_cherry_grove","abandoned_camp_pale_garden",
                     "abandoned_camp_dappled_forest","abandoned_camp_sparse_jungle" -> 26;
                default -> 0;
            };
            if(rad<=0)continue;
            int qx0=Math.max(0,(sx-rad+HALF)>>2),qx1=Math.min(511,(sx+rad+HALF)>>2);
            int qz0=Math.max(0,(sz-rad+HALF)>>2),qz1=Math.min(511,(sz+rad+HALF)>>2);
            int r2=rad*rad;
            int soft=rad+16;
            int s2=soft*soft;
            qx0=Math.max(0,(sx-soft+HALF)>>2);qx1=Math.min(511,(sx+soft+HALF)>>2);
            qz0=Math.max(0,(sz-soft+HALF)>>2);qz1=Math.min(511,(sz+soft+HALF)>>2);
            for(int qz=qz0;qz<=qz1;qz++){
                int dz=(-HALF+qz*4+2)-sz;
                for(int qx=qx0;qx<=qx1;qx++){
                    int dx=(-HALF+qx*4+2)-sx;
                    int d2=dx*dx+dz*dz;
                    if(d2<=r2)raw[qz*512+qx]=0;
                    else if(d2<s2){
                        float t=((float)Math.sqrt(d2)-rad)/16f;
                        t=t*t*(3f-2f*t);
                        raw[qz*512+qx]=Math.round(raw[qz*512+qx]*t);
                    }
                }
            }
        }
        // Feathered brush blur (radius 2 in quart cells = 8 blocks)
        byte[] tmp=new byte[512*512];
        byte[] out=new byte[512*512];
        for(int qz=0;qz<512;qz++){
            int row=qz*512;
            for(int qx=0;qx<512;qx++){
                int sum=0,cnt=0;
                for(int k=-2;k<=2;k++){
                    int xx=Math.clamp(qx+k,0,511);
                    sum+=raw[row+xx];cnt++;
                }
                tmp[row+qx]=(byte)(sum/cnt);
            }
        }
        for(int qz=0;qz<512;qz++){
            for(int qx=0;qx<512;qx++){
                int sum=0,cnt=0;
                for(int k=-2;k<=2;k++){
                    int zz=Math.clamp(qz+k,0,511);
                    sum+=tmp[zz*512+qx]&255;cnt++;
                }
                // Re-zero any water/shore cell strictly
                int i=index(-HALF+qx*4+2,-HALF+qz*4+2);
                out[qz*512+qx]=(water(i)>0||near(i)>128)?0:(byte)(sum/cnt);
            }
        }
        return out;
    }
    private static float hash2(int x,int z){
        long h=SEED^0x6A09E667F3BCC908L;
        h^=x*0x9E3779B97F4A7C15L;
        h^=z*0x94D049BB133111EBL;
        h=(h^(h>>>30))*0xBF58476D1CE4E5B9L;
        h=(h^(h>>>27))*0x94D049BB133111EBL;
        h^=h>>>31;
        return ((h>>>40)*(1f/(1<<23)))-1f;
    }
    private static float noise2(float x,float z){
        int ix=(int)Math.floor(x),iz=(int)Math.floor(z);
        float fx=x-ix,fz=z-iz;
        fx=fx*fx*(3f-2f*fx);fz=fz*fz*(3f-2f*fz);
        float a=hash2(ix,iz),b=hash2(ix+1,iz);
        float c=hash2(ix,iz+1),d=hash2(ix+1,iz+1);
        return (a+fx*(b-a))+fz*((c+fx*(d-c))-(a+fx*(b-a)));
    }
    public static float entranceMask(int x,int z){
        // Interpolate the painted mask around cell centers to remove 4-block jumps.
        float fx=Math.clamp((x+HALF-1.5f)/4f,0f,511f),fz=Math.clamp((z+HALF-1.5f)/4f,0f,511f);
        int a=(int)fx,b=(int)fz,c=Math.min(511,a+1),d=Math.min(511,b+1);
        float u=smooth(fx-a),v=smooth(fz-b);
        return ((1-v)*((1-u)*(ENTRANCE_MASK[b*512+a]&255)+u*(ENTRANCE_MASK[b*512+c]&255))
            +v*((1-u)*(ENTRANCE_MASK[d*512+a]&255)+u*(ENTRANCE_MASK[d*512+c]&255)))/255f;
    }
    public static float caveTrimAt(int x,int y,int z){
        int qx=Math.clamp((x+HALF)>>2,0,511);
        int qz=Math.clamp((z+HALF)>>2,0,511);
        int qy=Math.clamp((y+64)>>2,0,95);
        int bid=PROFILE[((qy*512)+qz)*512+qx]&255;
        return CAVE_TRIM[bid];
    }
    public static boolean isDeepDark(int x,int y,int z){
        int qx=Math.clamp((x+HALF)>>2,0,511);
        int qz=Math.clamp((z+HALF)>>2,0,511);
        int qy=Math.clamp((y+64)>>2,0,95);
        return "minecraft:deep_dark".equals(NAMES[BIOMES[((qy*512)+qz)*512+qx]&255]);
    }
    public static String biomeName(int x,int y,int z){
        int qx=Math.clamp((x+HALF)>>2,0,511);
        int qz=Math.clamp((z+HALF)>>2,0,511);
        int qy=Math.clamp((y+64)>>2,0,95);
        return NAMES[BIOMES[((qy*512)+qz)*512+qx]&255];
    }
    public static boolean allowRavineAt(int chunkX,int chunkZ){
        int bx=(chunkX<<4)+8,bz=(chunkZ<<4)+8;
        // Ravine sources outside the atlas remain native. The mask protects the sea floor.
        if(!inside(bx,bz))return true;
        int i=index(bx,bz);
        if(water(i)>0||near(i)>0)return false;
        // Keep only ~25% of ravines inside the custom map so they stay rare and dramatic.
        float mask=entranceMask(bx,bz);
        if(mask<0.28f)return false;
        long h=SEED^0x9E3779B97F4A7C15L;
        h^=chunkX*0xBF58476D1CE4E5B9L;
        h^=chunkZ*0x94D049BB133111EBL;
        h=(h^(h>>>30))*0xBF58476D1CE4E5B9L;
        h^=h>>>31;
        int roll=(int)(h&1023L);
        int budget=switch(ZONE[i]){
            case 9,13,22,40,43->60;
            case 2,3,4,5,6,16,17,31,47,51->260;
            default->130;
        };
        return roll<budget;
    }
    public static boolean isColdBiome(String id){
        return switch(id){
            case "minecraft:snowy_beach","minecraft:frozen_ocean","minecraft:deep_frozen_ocean",
                 "minecraft:cold_ocean","minecraft:deep_cold_ocean","minecraft:frozen_river",
                 "minecraft:snowy_plains","minecraft:snowy_taiga","minecraft:snowy_slopes",
                 "minecraft:frozen_peaks","minecraft:jagged_peaks","minecraft:ice_spikes",
                 "minecraft:grove","minecraft:ice_caves" -> true;
            default -> false;
        };
    }
    public static InputStream open(String file){
        return Objects.requireNonNull(Plan.class.getResourceAsStream("/anel/"+file),file);
    }
    static String[] lines(String file){
        try(var r=new BufferedReader(new InputStreamReader(open(file),java.nio.charset.StandardCharsets.UTF_8))){
            return r.lines().toArray(String[]::new);
        }catch(IOException e){throw new UncheckedIOException(e);}
    }
    private static byte[] bytes(String file,int size){
        try(var in=new GZIPInputStream(open(file))){
            byte[] a=in.readNBytes(size);
            if(a.length!=size||in.read()!=-1)throw new IOException(file);
            return a;
        }catch(IOException e){throw new UncheckedIOException(e);}
    }
    public static int index(int x,int z){return ((z+HALF)<<11)+x+HALF;}
    public static int h(int i){return DATA[i]&255;}
    public static int hs(int i){return SMOOTH_H[i]&255;}
    public static int water(int i){return DATA[i+SIZE]&255;}
    private static byte[] blurHeight(byte[] src,int n,int r){
        int[] tmp=new int[n*n];
        byte[] out=new byte[n*n];
        int win=2*r+1;
        for(int z=0;z<n;z++){
            int row=z*n;
            int sum=(r+1)*(src[row]&255);
            for(int x=1;x<=r;x++)sum+=src[row+x]&255;
            for(int x=0;x<n;x++){
                tmp[row+x]=sum;
                int add=src[row+Math.min(n-1,x+r+1)]&255;
                int sub=src[row+Math.max(0,x-r)]&255;
                sum+=add-sub;
            }
        }
        int denom=win*win;
        int half=denom/2;
        for(int x=0;x<n;x++){
            int sum=(r+1)*tmp[x];
            for(int z=1;z<=r;z++)sum+=tmp[z*n+x];
            for(int z=0;z<n;z++){
                out[z*n+x]=(byte)Math.clamp((sum+half)/denom,0,255);
                int add=tmp[Math.min(n-1,z+r+1)*n+x];
                int sub=tmp[Math.max(0,z-r)*n+x];
                sum+=add-sub;
            }
        }
        return out;
    }
    public static int near(int i){return DATA[i+2*SIZE]&255;}
    public static boolean inside(int x,int z){return x>=-HALF&&x<HALF&&z>=-HALF&&z<HALF;}
    public static int edge(int x){return Math.clamp(x,-HALF,HALF-1);}
    public static float fade(int x,int z){
        return smooth((OuterOcean.distance(x,z)-OuterOcean.LIMIT)/(float)BLEND);
    }
    public static NoiseBiomeResolver wrap(NoiseBiomeResolver base,List<Holder<Biome>> types){
        return (x,y,z)->{
            if(y< -16||y>=80)return base.getNoiseBiome(x,y,z);
            if(x< -256||x>=256||z< -256||z>=256){
                int bx=4*x+2,bz=4*z+2;
                if(OuterOcean.distance(bx,bz)>=OuterOcean.END)return base.getNoiseBiome(x,y,z);
                int qx=(edge(bx)+HALF)>>2, qz=(edge(bz)+HALF)>>2;
                int id=OuterOcean.biome(bx,bz,BIOMES[(31*512+qz)*512+qx]&255);
                if(id<0)return base.getNoiseBiome(x,y,z);
                if(y<4){
                    var below=base.getNoiseBiome(x,y,z);
                    switch(below.getRegisteredName()){
                        case "minecraft:deep_dark","minecraft:dripstone_caves","minecraft:lush_caves":return below;
                    }
                }
                return types.get(id);
            }
            int i=((y+16)*512+z+256)*512+x+256;
            return types.get(BIOMES[i]&255);
        };
    }
    public interface HasSeed {long anelSeed();}
    public interface Source {void anelEnable(boolean active);}
}
