package anel.mixin;
import anel.Plan;
import net.minecraft.world.level.levelgen.feature.*;
import net.minecraft.world.level.levelgen.*;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.util.RandomSource;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;

@Mixin({TreeFeature.class,FallenTreeFeature.class,BlockBlobFeature.class})
abstract class Trees {
    // Only the candidate origin is filtered. Vanilla picks species and shape.
    @Inject(method="place",at=@At("HEAD"),cancellable=true)
    private void protect(WorldGenLevel level,ChunkGenerator gen,RandomSource rng,BlockPos p,CallbackInfoReturnable<Boolean> ret){
        if(level.getSeed()!=Plan.SEED||!(gen instanceof NoiseBasedChunkGenerator g)||!g.stable(NoiseGeneratorSettings.OVERWORLD))return;
        int x=p.getX(),z=p.getZ();
        if(!Plan.inside(x,z))return;
        int i=Plan.index(x,z);
        if((x+283)*(x+283)+(z+667)*(z+667)<=81){ret.setReturnValue(false);return;}
        if((Object)this instanceof BlockBlobFeature){
            if(Plan.near(i)==255)ret.setReturnValue(false);
            return;
        }
        if(Plan.skin(i)==2||Plan.approach(i)||Plan.stony(i)&&Plan.h(i)>=100||Plan.beach(i)||Plan.water(i)>0){ret.setReturnValue(false);return;}
        if(Plan.near(i)>0){
            // Offset upper branches of large jungle trees can detach above the ocean.
            if(Plan.jungle(i)||Plan.biomeName(x,Plan.h(i),z).contains("jungle")){
                for(int a=x-6;a<=x+6;a++)for(int b=z-6;b<=z+6;b++)
                    if(Plan.inside(a,b)&&Plan.ocean(Plan.index(a,b))){ret.setReturnValue(false);return;}
            }
            for(int a=x;a<=x+1;a++)for(int b=z;b<=z+1;b++)
                if(Plan.inside(a,b)&&Plan.water(Plan.index(a,b))>0){ret.setReturnValue(false);return;}
        }
        if(Math.abs(x+173)>114||Math.abs(z+428)>114)return;
        float r=(float)Math.hypot(x+173,z+428);
        float thin=.82f*Plan.smooth((114-r)/37)*Plan.smooth((90-Plan.h(i))/12f);
        if(r<17||Plan.chance(x,z)<thin)ret.setReturnValue(false);
    }
}
