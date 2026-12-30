package anel.mixin;
import anel.Plan;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;
import net.minecraft.core.HolderGetter;
import net.minecraft.world.level.LevelHeightAccessor;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.*;
@Mixin(RandomState.class)
abstract class Generator {
    @Inject(method="createForGenerator",at=@At("HEAD"))
    private static void assign(HolderGetter<?> noises,long seed,ChunkGenerator gen,LevelHeightAccessor height,CallbackInfoReturnable<RandomState> callback){
        if(gen instanceof NoiseBasedChunkGenerator g&&g.stable(NoiseGeneratorSettings.OVERWORLD)&&g.getBiomeSource() instanceof Plan.Source s)
            s.anelEnable(seed==Plan.SEED);
    }
}
