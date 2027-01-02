package anel;
import java.io.*;
import java.util.*;
import net.minecraft.world.level.biome.BiomeManager;

/** Sample the plan using the game's Voronoi selection at terrain or sea level. */
public class Surface {
    public static void main(String[] args) throws Exception {
        net.minecraft.SharedConstants.tryDetectVersion();
        net.minecraft.server.Bootstrap.bootStrap();
        var names=Arrays.asList(Plan.NAMES);
        int[] selected={-1};
        var manager=new BiomeManager((qx,qy,qz)->{
            selected[0]=names.indexOf(Plan.biomeName(4*qx,4*qy,4*qz));
            return null; // Only the selected coordinates are needed.
        }, BiomeManager.obfuscateSeed(Plan.SEED));
        try(var out=new BufferedOutputStream(new FileOutputStream(args[0]))){
            for(int z=-1024;z<1024;z++)for(int x=-1024;x<1024;x++){
                selected[0]=-1;
                manager.getBiome(x,Math.max(62,Plan.h(Plan.index(x,z))),z);
                if(selected[0]<0)throw new IOException("Missing biome");
                out.write(selected[0]);
            }
        }
    }
}
