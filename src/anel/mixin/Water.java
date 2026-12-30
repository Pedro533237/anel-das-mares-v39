package anel.mixin;
import anel.*;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import net.minecraft.world.level.levelgen.*;
import net.minecraft.world.level.levelgen.densityfunction.*;
import net.minecraft.util.context.ContextMap;

@Mixin(NoiseChunk.class)
abstract class Water {
    @Redirect(method="<init>",at=@At(value="INVOKE",target="Lnet/minecraft/world/level/levelgen/Aquifer$Config;create(Lnet/minecraft/world/level/levelgen/densityfunction/DensitySamplerSet;Lnet/minecraft/world/level/levelgen/PositionalRandomFactory;Lnet/minecraft/world/level/levelgen/densityfunction/DensityVolume;Lnet/minecraft/world/level/levelgen/Aquifer$FluidPicker;)Lnet/minecraft/world/level/levelgen/Aquifer;"))
    private Aquifer localLevel(Aquifer.Config cfg,DensitySamplerSet samplers,PositionalRandomFactory random,DensityVolume v,Aquifer.FluidPicker picker,RandomState rs,DensityVolume volume,ContextMap fields,DensityFunction density,Aquifer.Config config,Aquifer.FluidPicker original){
        Aquifer vanilla=cfg.create(samplers,random,v,picker);
        if(rs.seed()!=Plan.SEED||!(density instanceof DensityFunctions.HolderHolder h)||!h.function().getRegisteredName().equals("minecraft:overworld/final_density"))return vanilla;
        return new Basin(vanilla);
    }
}
