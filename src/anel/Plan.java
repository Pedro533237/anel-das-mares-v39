package anel;
import java.io.*;
import java.util.*;
import java.util.zip.GZIPInputStream;
import net.minecraft.core.Holder;
import net.minecraft.world.level.biome.*;

public final class Plan {
    public static final long SEED=26427022L;
    public static final int SIDE=2048, HALF=1024, BLEND=128, GUARD=5;
    private static final int SIZE=SIDE*SIDE;
    public static final byte[] DATA=bytes("plan.gz",3*SIZE);
    private static final byte[] SMOOTH_H=blurHeight(blurHeight(DATA,SIDE,6),SIDE,6);
    private static final byte[] BIOMES=bytes("quart.gz",96*512*512);
    public static final String[] NAMES=lines("names.txt");
    public static final int MIN_WATER_BED, MAX_WATER;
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
        float t=Math.min(1f,(float)Math.hypot(x-edge(x),z-edge(z))/BLEND);
        return t*t*(3-2*t);
    }
    public static NoiseBiomeResolver wrap(NoiseBiomeResolver base,List<Holder<Biome>> types){
        return (x,y,z)->{
            if(x< -256||x>=256||z< -256||z>=256||y< -16||y>=80)return base.getNoiseBiome(x,y,z);
            int i=((y+16)*512+z+256)*512+x+256;
            return types.get(BIOMES[i]&255);
        };
    }
    public interface HasSeed {long anelSeed();}
    public interface Source {void anelEnable(boolean active);}
}
