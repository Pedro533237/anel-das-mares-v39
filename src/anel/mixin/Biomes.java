package anel.mixin;
import java.util.*;
import anel.Plan;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;
import net.minecraft.core.Holder;
import net.minecraft.world.level.biome.*;

@Mixin(MultiNoiseBiomeSource.class)
abstract class Biomes implements Plan.Source {
    @Unique private volatile List<Holder<Biome>> anelTypes;
    public void anelEnable(boolean active){
        if(!active){anelTypes=null;return;}
        var map=new HashMap<String,Holder<Biome>>();
        for(var b:((BiomeSource)(Object)this).possibleBiomes())map.put(b.getRegisteredName(),b);
        anelTypes=Arrays.stream(Plan.NAMES).map(n->Objects.requireNonNull(map.get(n),n)).toList();
    }
    @Inject(method={"createResolver","createResolverForChunk"},at=@At("RETURN"),cancellable=true,require=2)
    private void override(CallbackInfoReturnable<NoiseBiomeResolver> ret){
        var types=anelTypes;
        if(types!=null)ret.setReturnValue(Plan.wrap(ret.getReturnValue(),types));
    }
}
