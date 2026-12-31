package anel;
import net.minecraft.world.level.chunk.BlockColumn;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
// Vanilla reads top down before choosing snow or ice. Keep random gaps supported.
public final class IceColumn implements BlockColumn {
    private final BlockColumn column;
    private int last=-1;
    public IceColumn(BlockColumn c){column=c;}
    public BlockState getBlock(int y){
        var original=column.getBlock(y);
        if(y>Plan.MAX_WATER&&last==y+1&&original.isAir()){
            column.setBlock(y,Blocks.PACKED_ICE.defaultBlockState());
            last=y;
        }
        return original;
    }
    public void setBlock(int y,BlockState state){
        column.setBlock(y,state);
        last=y;
    }
}
