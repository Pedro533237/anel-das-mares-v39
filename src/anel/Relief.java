package anel;
import java.util.*;
import com.mojang.serialization.MapCodec;
import net.minecraft.world.level.levelgen.densityfunction.*;
import net.minecraft.util.Interval;
import static anel.Plan.*;

// Runtime graph only. Vanilla retains ownership of its serialized registries.
public record Relief(int mode,DensityFunction original) implements DensityFunction {
    public static final int SLOPE=1, TOP=2, DEPTH=3, FINAL=4, ENTRANCES=5, SPAGHETTI=6, CHEESE=7, NOODLE=8;
    private static final float LOW=.115f, ALPINE=.035f, DETAIL=.014f, TUNNEL=.035f;
    private static final float SHAFT_CHEESE=.226f, SHAFT_BIAS=.024f;
    private static final float MEGA_CAVE_SOFT_CAP=-0.18f;
    // Smooth horizontal support mapped from the prior seed. Depth varies with
    // both terrain noise and world coordinates, with no universal floor level.
    static float neck(int i,int x,int y,int z){
        if(y< -37||y>30||shaft(i)==0f)return 0f;
        float warp=value3(x/26f+31.2f,2.8f,z/26f-6.2f);
        float local=y+4f+warp*9f;
        float span=1f-smoothstep((Math.abs(local)-2f)/13f);
        float variation=value3(x/14f+3.7f,y/11f-8.5f,z/14f+.4f);
        return shaft(i)*span*(.90f+.50f*variation);
    }
    private static final float SURFACE_SLOPE=0.115f;
    private static final float CAVE_DEPTH_START=3f;
    private static final float CAVE_DEPTH_BLEND=18f;
    private static final float CAVE_NOISE_AMP=0.80f;
    private static final float CAVE_SLOPE_MIN=0.056f;
    private static final float CAVE_SLOPE_SPAN=0.050f;
    private static final float ENTRANCE_SEAL=0.35f;
    private static final float SPAGHETTI_MIN=-0.38f;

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
    static float value3(float x,float y,float z){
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
        // Domain-warp coordinates so tunnels & walls curve organically instead of running straight.
        float wx=value3(x/56f+11.3f,y/36f-4.1f,z/56f+7.9f)*14f;
        float wz=value3(x/56f-6.7f,y/36f+9.2f,z/56f-3.5f)*14f;
        float wy=value3(x/64f+2.4f,y/28f+6.8f,z/64f-8.1f)*6f;
        float px=x+wx,py=y+wy,pz=z+wz;
        return value3(px/40f,py/24f,pz/40f)*0.55f
              +value3(px/18f,py/12f,pz/18f)*0.30f
              +value3(px/9f, py/7f, pz/9f )*0.15f;
    }
    private static float slopeFactor(int x,int z){
        float wx=value3(x/80f+5.2f,0f,z/80f-3.4f)*20f;
        float wz=value3(x/80f-7.1f,13f,z/80f+4.6f)*20f;
        float n=0.5f+0.5f*(value3((x+wx)/96f,0f,(z+wz)/96f)*0.7f+value3((x+wx)/42f,17f,(z+wz)/42f)*0.3f);
        return CAVE_SLOPE_MIN+CAVE_SLOPE_SPAN*Math.clamp(n,0f,1f);
    }
    private static float macroCaveField(int x,int y,int z){
        // Warped 3D macro field creates occasional dramatic grand chambers mixed with tight winding caves.
        float wx=value3(x/120f-2.3f,y/60f+4.5f,z/120f+1.7f)*26f;
        float wz=value3(x/120f+6.1f,y/60f-3.2f,z/120f-5.9f)*26f;
        float px=x+wx,pz=z+wz;
        return value3(px/92f+3.1f,y/46f-1.7f,pz/92f+5.3f)*0.65f
              +value3(px/38f-4.2f,y/26f+2.9f,pz/38f-2.1f)*0.35f;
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
                case "minecraft:overworld/caves/entrances" -> ENTRANCES;
                case "minecraft:overworld/caves/spaghetti_2d" -> SPAGHETTI;
                case "minecraft:overworld/caves/noodle" -> NOODLE;
                default -> 0;
            }:0;
            if(f instanceof net.minecraft.world.level.levelgen.densityfunction.generator.NoiseFunction n
                &&n.noise().getRegisteredName().equals("minecraft:cave_cheese"))mode=CHEESE;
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
            int floor=center?h(i):OuterOcean.bed(x,z);
            float dh=floor+.5f-y;
            if(mode==CHEESE)return v+(1-fade)*((center?neck(i,x,y,z)*SHAFT_CHEESE:0f)+LOW+(ALPINE-LOW)*peak(i)*smoothstep((dh-25)/32));
            if(mode==NOODLE)return v-(1-fade)*TUNNEL*smoothstep((dh-14)/19);
            if(mode==ENTRANCES){
                // Minimal necessary cave entrances in painted zones; full connectivity deep underground.
                float allow=entranceMask(edge(x),edge(z));
                float deepConnector=smoothstep((dh-10f)/14f);
                float weight=Math.max(allow,deepConnector);
                float capped=Math.max(v,-0.55f);
                float gated=ENTRANCE_SEAL+weight*(capped-ENTRANCE_SEAL);
                return gated+fade*(v-gated);
            }
            if(mode==SPAGHETTI){
                // Prevent spaghetti tunnels from carving overly huge trenches or slicing un-painted surfaces.
                float allow=entranceMask(edge(x),edge(z));
                float seal=smoothstep((18-dh)/10)*smoothstep(1-allow/.32f);
                float sealed=v+seal*(Math.max(v,.35f)-v);
                float local=Math.max(sealed,SPAGHETTI_MIN);
                return local+fade*(v-local);
            }
            if(mode==FINAL){
                // Only the approach to each existing cave is custom. Work in the
                // density field, keeping a load-bearing floor and free headroom.
                int foot=feet(i);
                if(center&&foot>0){
                    if(y>=foot&&y<=roof(i))return Math.min(v,-.22f);
                    if(y<foot&&y>=foot-2&&dh>0)return Math.max(v,.27f);
                }
                if(!center && dh<=GUARD && fade==0f)
                    return Math.clamp(dh*.09f,-.4f,.4f);
                if(dh< -6||y<=-58)return v;
                float coast=near(i)/255f*smoothstep((GUARD+3-dh)/3);
                float lid=0;
                if(dh<16){
                    float allow=smoothstep((entranceMask(edge(x),edge(z))-.12f)/.34f);
                    lid=(1-allow)*smoothstep((16-dh)/11)*smoothstep((dh+6)/6);
                }
                float out=v+Math.max(lid,coast)*(Math.clamp(dh*.09f,-.4f,.4f)-v);
                // Shrink oversized underground cavities smoothly across all open rock/air (not just the thin shell).
                if(dh>8){
                    float deep=smoothstep((dh-8)/14f);
                    float macro=macroCaveField(x,y,z);
                    float biomeTrim=caveTrimAt(edge(x),y,edge(z));
                    float detail=value3(x*.17f+macro,y*.21f,z*.17f-macro)*DETAIL;
                    if(out<0f){
                        // Push deeply negative cheese voids back up toward natural chamber sizes
                        float trim=Math.max(0f,biomeTrim+macro*.016f);
                        out+=deep*(trim+detail*smoothstep((.12f-Math.abs(out))/.08f));
                        // Soft cap against gigantic empty super-caverns (keeps Deep Dark intact)
                        if(out<MEGA_CAVE_SOFT_CAP&&!isDeepDark(edge(x),y,edge(z))){
                            float excess=MEGA_CAVE_SOFT_CAP-out;
                            out=MEGA_CAVE_SOFT_CAP-excess*0.32f;
                        }
                    }else if(out<.12f){
                        out+=deep*smoothstep((.12f-out)/.08f)*(Math.max(0f,biomeTrim+macro*.012f)+detail);
                    }
                }
                if(center&&dh>24&&out<.08f&&shaft(i)>0f)
                    out+=SHAFT_BIAS*neck(i,x,y,z)*smoothstep((.08f-out)/.08f);
                return out+fade*(v-out);
            }
            float local;
            if(mode==TOP){
                local=floor+.5f;
            }else if(mode==DEPTH){
                float t=smoothstep((dh-CAVE_DEPTH_START)/CAVE_DEPTH_BLEND);
                float effDh=t<=0f?dh:Math.max(dh*0.55f,dh+t*(center?hs(i)-floor:0));
                local=effDh/128f;
            }else{
                // Preserve exact surface shape while restoring organic 3D noise and varying
                // slope underground so range_choice(1.5625) and cheese caves feel vanilla.
                float t=smoothstep((dh-CAVE_DEPTH_START)/CAVE_DEPTH_BLEND);
                if(t<=0f){
                    local=dh*SURFACE_SLOPE;
                }else{
                    float effDh=Math.max(dh*0.55f,dh+t*(center?hs(i)-floor:0));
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
                if(!inside(x,z)&&fade(x,z)>=1f)continue;
                for(int iy=0;iy<vol.sizeY();iy++){
                    int j=vol.indexUnchecked(ix,iy,iz);
                    buf.set(j,change(buf.get(j),x,vol.blockY(iy),z));
                }
            }
        }
    }
}
