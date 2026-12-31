package anel.mixin;
import anel.Plan;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.levelgen.carver.*;
import net.minecraft.util.RandomSource;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import net.minecraft.world.level.levelgen.*;
import net.minecraft.world.level.levelgen.blending.Blender;
import net.minecraft.world.level.chunk.*;
import net.minecraft.world.level.biome.NoiseBiomeResolver;
import net.minecraft.server.level.WorldGenRegion;
import net.minecraft.world.level.LevelHeightAccessor;

@Mixin(NoiseBasedChunkGenerator.class)
abstract class Ravines {
    // Decide once per source coordinate, never by the receiving chunk.
    @Redirect(method="generateCarvingMask",at=@At(value="INVOKE",target="Lnet/minecraft/world/level/levelgen/carver/WorldCarver;carve(Lnet/minecraft/world/level/levelgen/VerticalAnchor$Context;Lnet/minecraft/util/RandomSource;Lnet/minecraft/world/level/ChunkPos;Lnet/minecraft/world/level/ChunkPos;Lnet/minecraft/world/level/chunk/CarverOutput;)Z"))
    private boolean ravine(WorldCarver carver,VerticalAnchor.Context cfg,RandomSource rng,ChunkPos to,ChunkPos from,CarverOutput out,ChunkAccess chunk,Blender blender,RandomState rs,WorldGenRegion region,NoiseBiomeResolver br,LevelHeightAccessor ht,VerticalAnchor.Context ctx){
        if(carver instanceof CanyonWorldCarver&&rs.seed()==Plan.SEED
           &&((NoiseBasedChunkGenerator)(Object)this).stable(NoiseGeneratorSettings.OVERWORLD)
           &&!Plan.allowRavineAt(from.x(),from.z()))return false;
        return carver.carve(cfg,rng,to,from,out);
    }
}
