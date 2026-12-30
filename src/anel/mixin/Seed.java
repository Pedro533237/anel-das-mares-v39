package anel.mixin;
import anel.Plan;
import org.spongepowered.asm.mixin.*;
@Mixin(targets="net.minecraft.world.level.levelgen.RandomState$1")
abstract class Seed implements Plan.HasSeed {
    @Shadow @Final private long val$seed;
    public long anelSeed(){return val$seed;}
}
