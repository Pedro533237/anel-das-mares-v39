package anel.mixin;
import anel.*;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import net.minecraft.world.level.levelgen.*;
import net.minecraft.world.level.levelgen.material.rule.RuleEvaluator;
import net.minecraft.world.level.chunk.*;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.biome.Biome;
@Mixin(ChunkTerrainBuilder.class)
abstract class Coast {
    @Redirect(method="fillColumn",at=@At(value="INVOKE",target="Lnet/minecraft/world/level/levelgen/material/rule/RuleEvaluator;tryApply(III)Lnet/minecraft/world/level/block/state/BlockState;"),require=2)
    private BlockState shore(RuleEvaluator rule,int x,int y,int z,ChunkAccess chunk,NoiseColumn column,int bx,int bz,CarvingMask.Column carving,Aquifer aquifer){
        var b=rule.tryApply(x,y,z);
        if(b!=null&&y>=50&&aquifer instanceof Basin&&Plan.inside(x,z)){
            int i=Plan.index(x,z);
            // Mix exposed rock with earth beneath the summit and on the flanks.
            int depth=Plan.h(i)-y;
            if(Plan.skin(i)!=0&&depth>=0&&depth<=3&&(Plan.soil(b)||b.is(Blocks.GRAVEL)||b.is(Blocks.STONE)||b.is(Blocks.SNOW_BLOCK))){
                if(Plan.skin(i)==2)return Blocks.STONE.defaultBlockState();
                return (depth==0?Blocks.GRASS_BLOCK:Blocks.DIRT).defaultBlockState();
            }
            // Variação local nas faces de pedra dos novos picos. Não troca minérios.
            if(y>105&&depth>=0&&depth<=5&&b.is(Blocks.STONE)&&Plan.stony(i)
                &&((x>=264&&x<780&&z>=92&&z<408)||(x>=-576&&x< -300&&z>=-288&&z< -92))
                &&"minecraft:stony_peaks".equals(Plan.biomeName(x,y,z))){
                double vein=Math.sin(.047*x+.036*z+.015*y)+.39*Math.cos(.086*z-.018*x)+.14*Math.sin(.15*x+.084*z);
                if(Math.abs(vein)<.135)return Blocks.CALCITE.defaultBlockState();
            }
            if(Plan.stony(i)&&y>90&&y>=Plan.h(i)-6&&(Plan.soil(b)||b.is(Blocks.GRAVEL))){
                // Discontinuous pale mineral seams in the exposed ridge, never on a beach.
                double band=Math.sin(x*.068+z*.036)+.52*Math.sin(z*.14-x*.039+y*.074);
                if(Math.abs(band)<.12&&y>104)return Blocks.CALCITE.defaultBlockState();
                return Blocks.STONE.defaultBlockState();
            }
            if(Plan.feet(i)>0&&y>Plan.roof(i)&&y<=Plan.roof(i)+2&&(b.is(Blocks.SAND)||b.is(Blocks.GRAVEL)||b.is(Blocks.RED_SAND)))return Blocks.STONE.defaultBlockState();
            if(Plan.water(i)>0&&y>Plan.MAX_WATER&&(Plan.soil(b)||b.is(Blocks.GRAVEL)||b.is(Blocks.SAND)||b.is(Blocks.SANDSTONE)||b.is(Blocks.MUD)))return Blocks.AIR.defaultBlockState();
            if(b.is(Blocks.SANDSTONE)&&(Plan.coldBeach(i)||Plan.isColdBiome(Plan.biomeName(x,y,z))))
                return (y>=Plan.h(i)-1?Blocks.GRAVEL:Blocks.STONE).defaultBlockState();
            if(Plan.redShore(i)&&depth>=0&&depth<=4&&(b.is(Blocks.SAND)||b.is(Blocks.SANDSTONE)||b.is(Blocks.GRAVEL)))return Plan.shore(i,y);
            if(Plan.beach(i)&&y>=Plan.h(i)-5&&Plan.soil(b))
                return Plan.shore(i,y);
        }
        return b;
    }
    @Redirect(method="fillChunk",at=@At(value="INVOKE",target="Lnet/minecraft/world/level/levelgen/SurfaceExtensions;extendFrozenOcean(ILnet/minecraft/world/level/biome/Biome;Lnet/minecraft/world/level/chunk/BlockColumn;III)V"))
    private void iceberg(SurfaceExtensions ex,int min,Biome biome,BlockColumn col,int x,int z,int top,ChunkAccess chunk,NoiseChunk noise,CarvingMask mask){
        boolean sea=noise.aquifer() instanceof Basin&&Plan.inside(x,z)&&Plan.water(Plan.index(x,z))>0;
        ex.extendFrozenOcean(min,biome,sea?new IceColumn(col):col,x,z,top);
    }
}
