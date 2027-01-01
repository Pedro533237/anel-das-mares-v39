package anel.mixin;
import anel.Plan;
import anel.OuterOcean;
import java.util.Set;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.levelgen.*;
import net.minecraft.world.level.levelgen.blending.Blender;
import net.minecraft.world.level.chunk.*;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.NoiseBiomeResolver;
import net.minecraft.server.level.WorldGenRegion;
import net.minecraft.world.level.LevelHeightAccessor;
import net.minecraft.world.level.StructureManager;
@Mixin(NoiseBasedChunkGenerator.class)
abstract class Carvers {
    @Inject(method="generateCarvingMask",at=@At("RETURN"))
    private void keepBed(ChunkAccess chunk,Blender blender,RandomState rs,WorldGenRegion region,NoiseBiomeResolver br,LevelHeightAccessor ht,VerticalAnchor.Context ctx,CallbackInfoReturnable<CarvingMask> ret){
        var mask=ret.getReturnValue();
        if(mask==null||rs.seed()!=Plan.SEED||!((NoiseBasedChunkGenerator)(Object)this).stable(NoiseGeneratorSettings.OVERWORLD))return;
        int x0=chunk.getPos().getMinBlockX(),z0=chunk.getPos().getMinBlockZ();
        if(OuterOcean.distance(x0,z0)<OuterOcean.END+16)mask.applyFilter((x,y,z)->{
            int bx=x+x0,bz=z+z0;
            int ex=Plan.edge(bx),ez=Plan.edge(bz);
            int i=Plan.index(ex,ez);
            float fade=Plan.inside(bx,bz)?0f:Plan.fade(bx,bz);
            int foot=Plan.feet(i);
            if(foot>0&&y>=foot-2&&y<foot)return false;
            float proximity=(Plan.near(i)/255f)*(1f-fade);
            int hv=Plan.inside(bx,bz)?Plan.h(i):OuterOcean.bed(bx,bz);
            // 1) Never carve the water bed or shoreline buffer
            if(proximity>0f&&y>=hv-Plan.GUARD+16*(1-proximity)*(1-proximity))return false;
            // 2) WorldPainter-style gate: ravines & classic caves only breach the surface in painted zones
            float cover=16-25*Plan.smooth(Plan.entranceMask(ex,ez)/.49f);
            return fade>=1f||y<hv-cover+fade*384f;
        });
    }
}
