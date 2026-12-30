package anel.mixin;
import anel.Plan;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;
import net.minecraft.world.level.levelgen.*;
import net.minecraft.world.level.levelgen.blending.Blender;
import net.minecraft.world.level.chunk.*;
import net.minecraft.world.level.biome.NoiseBiomeResolver;
import net.minecraft.server.level.WorldGenRegion;
import net.minecraft.world.level.LevelHeightAccessor;
@Mixin(NoiseBasedChunkGenerator.class)
abstract class Carvers {
    @Inject(method="generateCarvingMask",at=@At("RETURN"))
    private void keepBed(ChunkAccess chunk,Blender blender,RandomState rs,WorldGenRegion region,NoiseBiomeResolver br,LevelHeightAccessor ht,VerticalAnchor.Context ctx,CallbackInfoReturnable<CarvingMask> ret){
        var mask=ret.getReturnValue();
        if(mask==null||rs.seed()!=Plan.SEED||!((NoiseBasedChunkGenerator)(Object)this).stable(NoiseGeneratorSettings.OVERWORLD))return;
        int x0=chunk.getPos().getMinBlockX(),z0=chunk.getPos().getMinBlockZ();
        if(x0>=-Plan.HALF-Plan.BLEND&&x0<Plan.HALF+Plan.BLEND&&z0>=-Plan.HALF-Plan.BLEND&&z0<Plan.HALF+Plan.BLEND)mask.applyFilter((x,y,z)->{
            int bx=x+x0,bz=z+z0;
            int i=Plan.index(Plan.edge(bx),Plan.edge(bz));
            float fade=Plan.inside(bx,bz)?0f:Plan.fade(bx,bz);
            float proximity=(Plan.near(i)/255f)*(1f-fade);
            return proximity<=0f||y<Plan.h(i)-Plan.GUARD+16*(1-proximity)*(1-proximity);
        });
    }
}
