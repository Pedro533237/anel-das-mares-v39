package anel;
import net.minecraft.world.level.levelgen.Aquifer;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;

// Boundary condition for open surface water only. Cave fluids stay native.
public final class Basin implements Aquifer {
    private final Aquifer delegate;
    private boolean surface;
    public Basin(Aquifer vanilla){delegate=vanilla;}
    public BlockState computeSubstance(int x,int y,int z,double density){
        surface=false;
        if(y<=Plan.MAX_WATER && y>Plan.MIN_WATER_BED && density<=0 && Plan.inside(x,z)){
            int i=Plan.index(x,z);
            if(y>Plan.h(i) && y<=Plan.water(i)){
                surface=true;
                return Blocks.WATER.defaultBlockState();
            }
        }
        if(y<=62 && y>0 && density<=0 && !Plan.inside(x,z)
                && OuterOcean.distance(x,z)<=OuterOcean.LIMIT && y>OuterOcean.bed(x,z)){
            surface=true;
            return Blocks.WATER.defaultBlockState();
        }
        return delegate.computeSubstance(x,y,z,density);
    }
    public boolean shouldScheduleFluidUpdate(){return !surface&&delegate.shouldScheduleFluidUpdate();}
}
