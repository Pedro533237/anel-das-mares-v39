package anel;
import java.util.*;
import com.mojang.serialization.MapCodec;
import net.minecraft.world.level.levelgen.densityfunction.*;
import net.minecraft.util.Interval;
import static anel.Plan.*;

// Runtime graph only. Vanilla retains ownership of its serialized registries.
public record Relief(int mode,DensityFunction original) implements DensityFunction {
    public static final int SLOPE=1, TOP=2, DEPTH=3, FINAL=4;
    private static final float SURFACE_SLOPE=0.115f;
    private static final float CAVE_DEPTH_START=3f;
    private static final float CAVE_DEPTH_BLEND=18f;
    private static final float CAVE_NOISE_AMP=0.85f;
    private static final float CAVE_SLOPE_MIN=0.058f;
    private static final float CAVE_SLOPE_SPAN=0.052f;

    private static float smoothstep(float t){
        float c=Math.clamp(t,0f,1f);
        return c*c*(3f-2f*c);
    }
    private static float hash3(int x,int y,int z){
        long h=SEED;
        h^=x*0x9E3779B97F4A7C15L;
        h^=y*0xBF58476D1CE4E5B9L;
        h^=z*0x94D049BB133111EBL;
        h=(h^(h>>>30))*0xBF58476D1CE4E5B9L;
        h=(h^(h>>>27))*0x94D049BB133111EBL;
        h^=h>>>31;
        return ((h>>>40)*(1f/(1<<23)))-1f;
    }
    private static float value3(float x,float y,float z){
        int ix=(int)Math.floor(x),iy=(int)Math.floor(y),iz=(int)Math.floor(z);
        float fx=smoothstep(x-ix),fy=smoothstep(y-iy),fz=smoothstep(z-iz);
        float c000=hash3(ix,iy,iz),     c100=hash3(ix+1,iy,iz);
        float c010=hash3(ix,iy+1,iz),   c110=hash3(ix+1,iy+1,iz);
        float c001=hash3(ix,iy,iz+1),   c101=hash3(ix+1,iy,iz+1);
        float c011=hash3(ix,iy+1,iz+1), c111=hash3(ix+1,iy+1,iz+1);
        float x00=c000+fx*(c100-c000), x10=c010+fx*(c110-c010);
        float x01=c001+fx*(c101-c001), x11=c011+fx*(c111-c011);
        float y0=x00+fy*(x10-x00),     y1=x01+fy*(x11-x01);
        return y0+fz*(y1-y0);
    }
    private static float fbm3(int x,int y,int z){
        return value3(x/40f,y/24f,z/40f)*0.55f
              +value3(x/18f,y/12f,z/18f)*0.30f
              +value3(x/9f, y/7f, z/9f )*0.15f;
    }
    private static float slopeFactor(int x,int z){
        float n=0.5f+0.5f*(value3(x/96f,0f,z/96f)*0.7f+value3(x/42f,17f,z/42f)*0.3f);
        return CAVE_SLOPE_MIN+CAVE_SLOPE_SPAN*Math.clamp(n,0f,1f);
    }
    public static class Rewrite implements DfRewriteRule {
        private final Map<DensityFunction,DensityFunction> seen=new IdentityHashMap<>();
        @Override public DensityFunction rewrite(DensityFunction f){
            var known=seen.get(f);
            if(known!=null)return known;
            int mode=f instanceof DensityFunctions.HolderHolder ref?switch(ref.function().getRegisteredName()){
                case "minecraft:overworld/sloped_cheese" -> SLOPE;
                case "minecraft:overworld/preliminary_surface_level" -> TOP;
                case "minecraft:overworld/depth" -> DEPTH;
                case "minecraft:overworld/final_density" -> FINAL;
                default -> 0;
            }:0;
            DensityFunction result=mode==0?f.rewriteChildren(this):
                new Relief(mode,mode==FINAL?f.rewriteChildren(this):f);
            seen.put(f,result);
            return result;
        }
    }
    public Interval range(){return Interval.ofSymmetric(1000000f);}
    public int domainAxes(){return original.domainAxes()|AXIS_X|AXIS_Z|(mode==TOP?0:AXIS_Y);}
    public MapCodec<? extends DensityFunction> codec(){throw new UnsupportedOperationException("runtime density");}
    public DensityFunction rewriteChildren(DfRewriteRule r){
        var o=r.rewrite(original);
        return o==original?this:new Relief(mode,o);
    }
    public DensitySampler compileSampler(CompileContext ctx){return new Field(mode,original.compileSampler(ctx));}
    record Field(int mode,DensitySampler vanilla) implements DensitySampler {
        private float change(float v,int x,int y,int z){
            boolean center=inside(x,z);
            float fade=center?0:fade(x,z);
            if(fade>=1)return v;
            int i=index(edge(x),edge(z));
            float dh=h(i)+.5f-y;
            if(mode==FINAL){
                // Resolve sub-cell coastline detail after vanilla's 4x8x4 interpolation.
                // Keep the entire vanilla density (including caves) below the bed buffer.
                if(near(i)==0||dh>GUARD+3)return v;
                float k=smoothstep((GUARD+3-dh)/3f)*(1-fade)*(near(i)/255f);
                return v+k*(Math.clamp(dh*.09f,-.4f,.4f)-v);
            }
            float local;
            if(mode==TOP){
                local=h(i)+.5f;
            }else if(mode==DEPTH){
                float t=smoothstep((dh-CAVE_DEPTH_START)/CAVE_DEPTH_BLEND);
                float effDh=t<=0f?dh:Math.max(dh*0.55f,dh+t*(hs(i)-h(i)));
                local=effDh/128f;
            }else{
                // Preserve exact surface shape while restoring organic 3D noise and varying
                // slope underground so range_choice(1.5625) and cheese caves feel vanilla.
                float t=smoothstep((dh-CAVE_DEPTH_START)/CAVE_DEPTH_BLEND);
                if(t<=0f){
                    local=dh*SURFACE_SLOPE;
                }else{
                    float effDh=Math.max(dh*0.55f,dh+t*(hs(i)-h(i)));
                    float slope=SURFACE_SLOPE+t*(slopeFactor(x,z)-SURFACE_SLOPE);
                    float organic=fbm3(x,y,z)*CAVE_NOISE_AMP*t*smoothstep((dh-5f)/12f);
                    local=effDh*slope+organic;
                    if(dh>=6f&&local<0.35f)local=0.35f;
                }
            }
            return local+fade*(v-local);
        }
        public float sampleValue(SamplerContext ctx,int x,int y,int z){
            return change(vanilla.sampleValue(ctx,x,y,z),x,y,z);
        }
        public void sampleVolume(SamplerContext ctx,DensityBuffer buf,DensityVolume vol){
            vanilla.sampleVolume(ctx,buf,vol);
            for(int ix=0;ix<vol.sizeX();ix++)for(int iz=0;iz<vol.sizeZ();iz++){
                int x=vol.blockX(ix),z=vol.blockZ(iz);
                if((!inside(x,z)&&fade(x,z)>=1f)||(mode==FINAL&&near(index(edge(x),edge(z)))==0))continue;
                for(int iy=0;iy<vol.sizeY();iy++){
                    int j=vol.indexUnchecked(ix,iy,iz);
                    buf.set(j,change(buf.get(j),x,vol.blockY(iy),z));
                }
            }
        }
    }
}
