package anel.mixin;
import anel.*;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import net.minecraft.world.level.levelgen.densityfunction.*;
@Mixin(DensityFunctionCompiler.class)
abstract class Compiler {
    @Shadow @Final private DensityFunction.CompileContext context;
    @ModifyVariable(method="preprocessFunction",at=@At("HEAD"),argsOnly=true)
    private DensityFunction anelGraph(DensityFunction f){
        return context instanceof Plan.HasSeed s&&s.anelSeed()==Plan.SEED?new Relief.Rewrite().rewrite(f):f;
    }
}
