package anel.mixin;
import anel.Plan;
import net.minecraft.world.level.levelgen.feature.GeodeFeature;
import net.minecraft.world.level.levelgen.*;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.util.RandomSource;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;

@Mixin(GeodeFeature.class)
abstract class Geodes {
    // Veto candidate origins whose generation envelope could puncture the planned bed.
    @Inject(method="place",at=@At("HEAD"),cancellable=true)
    private void protect(WorldGenLevel level,ChunkGenerator gen,RandomSource rng,BlockPos p,CallbackInfoReturnable<Boolean> ret){
        if(level.getSeed()!=Plan.SEED||!(gen instanceof NoiseBasedChunkGenerator g)||!g.stable(NoiseGeneratorSettings.OVERWORLD))return;
        var geo=(GeodeFeature)(Object)this;
        int lo=geo.minGenOffset(),hi=geo.maxGenOffset();
        if(p.getY()+hi<Plan.MIN_WATER_BED-1)return;
        for(int x=p.getX()+lo;x<=p.getX()+hi;x++)for(int z=p.getZ()+lo;z<=p.getZ()+hi;z++){
            if(Plan.inside(x,z)){
                int i=Plan.index(x,z);
                if(Plan.water(i)>0&&p.getY()+hi>=Plan.h(i)-1){
                    ret.setReturnValue(false);return;
                }
            }
        }
    }
}
