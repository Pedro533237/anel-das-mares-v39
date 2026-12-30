package anel.mixin;
import anel.*;
import java.util.HashMap;
import java.util.concurrent.CompletableFuture;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;
import net.minecraft.core.*;
import net.minecraft.world.level.*;
import net.minecraft.world.level.chunk.*;
import net.minecraft.world.level.levelgen.*;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplateManager;
import net.minecraft.resources.ResourceKey;

@Mixin(ChunkGenerator.class)
abstract class Starts {
    @Unique
    private boolean anel$isTarget(ChunkGeneratorStructureState state,ResourceKey<Level> dimension){
        return dimension==Level.OVERWORLD
            &&state.getLevelSeed()==Plan.SEED
            &&(Object)this instanceof NoiseBasedChunkGenerator g
            &&g.stable(NoiseGeneratorSettings.OVERWORLD);
    }
    @Inject(method="createStructures",at=@At("RETURN"),cancellable=true)
    private void preventOverlap(HolderGetter.Provider provider,ChunkGeneratorStructureState state,StructureManager manager,ChunkAccess chunk,StructureTemplateManager templates,ResourceKey<Level> dimension,CallbackInfoReturnable<CompletableFuture<ChunkAccess>> ret){
        if(!anel$isTarget(state,dimension))return;
        var pos=chunk.getPos();
        if(Plan.inside(pos.getMinBlockX(),pos.getMinBlockZ())||Anchors.fixed(pos))return;
        ret.setReturnValue(ret.getReturnValue().thenApply(c->{
            var map=new HashMap<>(c.getAllStarts());
            if(map.values().removeIf(s->s!=null&&!s.getPieces().isEmpty()&&s.getBoundingBox().intersects(-1024,-1024,1023,1023)))c.setAllStarts(map);
            return c;
        }));
    }
    @Inject(method="createStructures",at=@At("HEAD"),cancellable=true)
    private void planned(HolderGetter.Provider provider,ChunkGeneratorStructureState state,StructureManager manager,ChunkAccess chunk,StructureTemplateManager templates,ResourceKey<Level> dimension,CallbackInfoReturnable<CompletableFuture<ChunkAccess>> ret){
        if(!anel$isTarget(state,dimension)||!(provider instanceof RegistryAccess reg))return;
        if(Anchors.place(reg,manager,chunk,templates))ret.setReturnValue(CompletableFuture.completedFuture(chunk));
    }
}
