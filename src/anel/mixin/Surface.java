package anel.mixin;
import anel.Plan;
import net.minecraft.server.level.WorldGenRegion;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.core.BlockPos;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;

// At placement, reserve the water volume. Never touch completed chunks or player edits.
@Mixin(WorldGenRegion.class)
abstract class Surface {
    @ModifyVariable(method="setBlock",at=@At("HEAD"),argsOnly=true)
    private BlockState basinState(BlockState state,BlockPos p,BlockState proposed,int flags,int depth){
        int y=p.getY();
        if(y<Plan.MIN_WATER_BED-1||y>Plan.MAX_WATER||!Plan.inside(p.getX(),p.getZ()))return state;
        var region=(WorldGenRegion)(Object)this;
        if(region.getSeed()!=Plan.SEED||region.getLevel().dimension()!=Level.OVERWORLD)return state;
        int i=Plan.index(p.getX(),p.getZ());
        if(Plan.water(i)<y||y<=Plan.h(i)){
            if(state.isAir()&&Plan.near(i)==255&&y>=Plan.h(i)-1&&y<=Plan.h(i))
                return region.getBlockState(p);
            return state;
        }
        var f=state.getFluidState();
        if(state.isAir()||state.getBlock()==Blocks.LAVA||(!f.isEmpty()&&f.is(FluidTags.WATER)&&!f.isSource()))return Blocks.WATER.defaultBlockState();
        if(state.hasProperty(BlockStateProperties.WATERLOGGED))return state.setValue(BlockStateProperties.WATERLOGGED,true);
        return state;
    }
}
