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

// At placement, reserve the water volume, stop floating dirt/grass at Y=63 above water,
// and avoid jarring sandstone on cold/snowy beaches. Never touch completed chunks or player edits.
@Mixin(WorldGenRegion.class)
abstract class Surface {
    @ModifyVariable(method="setBlock",at=@At("HEAD"),argsOnly=true)
    private BlockState basinState(BlockState state,BlockPos p,BlockState proposed,int flags,int depth){
        int y=p.getY();
        if(y<Plan.MIN_WATER_BED-1||y>160||!Plan.inside(p.getX(),p.getZ()))return state;
        var region=(WorldGenRegion)(Object)this;
        if(region.getSeed()!=Plan.SEED||region.getLevel().dimension()!=Level.OVERWORLD)return state;
        int i=Plan.index(p.getX(),p.getZ());
        int w=Plan.water(i),hv=Plan.h(i);
        if(Plan.beach(i)&&Plan.soil(state)&&y>=hv-4&&y<=hv+1)return Plan.shore(i,y);
        if(y>Plan.MAX_WATER&&w>0){
            if((state.is(Blocks.SNOW_BLOCK)||state.is(Blocks.PACKED_ICE)||state.is(Blocks.BLUE_ICE))&&region.getBlockState(p.below()).isAir())return region.getBlockState(p);
            if(state.isAir()){
                var above=region.getBlockState(p.above());
                if(above.is(Blocks.PACKED_ICE)||above.is(Blocks.BLUE_ICE)||above.is(Blocks.SNOW_BLOCK))return region.getBlockState(p);
            }
        }
        // 1) Stop floating terrain blocks directly over open planned water (e.g. grass_block/dirt at Y=63).
        if(y>Plan.MAX_WATER&&w==Plan.MAX_WATER&&hv<w){
            var b=state.getBlock();
            if(b==Blocks.GRASS_BLOCK||b==Blocks.DIRT||b==Blocks.COARSE_DIRT||b==Blocks.ROOTED_DIRT
                ||b==Blocks.MUD||b==Blocks.PODZOL||b==Blocks.SAND||b==Blocks.RED_SAND
                ||b==Blocks.GRAVEL||b==Blocks.SANDSTONE||b==Blocks.RED_SANDSTONE){
                return region.getBlockState(p);
            }
            return state;
        }
        // 2) Replace jarring yellow sandstone on cold/snowy beaches with stone/gravel.
        if(state.getBlock()==Blocks.SANDSTONE&&y>=50&&y<=Plan.MAX_WATER+3){
            String biome=Plan.biomeName(p.getX(),y,p.getZ());
            if(Plan.isColdBiome(biome)){
                return y>=hv-1?Blocks.GRAVEL.defaultBlockState():Blocks.STONE.defaultBlockState();
            }
        }
        if(y>Plan.MAX_WATER)return state;
        if(w<y||y<=hv){
            if(state.isAir()&&Plan.near(i)==255&&y>=hv-1&&y<=hv)
                return region.getBlockState(p);
            return state;
        }
        var f=state.getFluidState();
        if(state.isAir()||state.getBlock()==Blocks.LAVA||(!f.isEmpty()&&f.is(FluidTags.WATER)&&!f.isSource()))return Blocks.WATER.defaultBlockState();
        if(state.hasProperty(BlockStateProperties.WATERLOGGED))return state.setValue(BlockStateProperties.WATERLOGGED,true);
        return state;
    }
}
