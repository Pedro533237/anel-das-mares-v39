package anel;
import java.io.*;
public class SeaChart {
 public static void main(String[] args) throws Exception{
   net.minecraft.SharedConstants.tryDetectVersion(); net.minecraft.server.Bootstrap.bootStrap();
   try (var o=new BufferedOutputStream(new FileOutputStream(args[0]))){
    for(int z=-2040;z<=2040;z+=2)for(int x=-2040;x<=2040;x+=2){
     int i=Plan.index(Plan.edge(x),Plan.edge(z));
     int b=java.util.Arrays.asList(Plan.NAMES).indexOf(Plan.biomeName(x,62,z));
     boolean core=Plan.inside(x,z);
     o.write(core?Plan.h(i):OuterOcean.bed(x,z));
     o.write(core?b:OuterOcean.biome(x,z,b));
    }
   }
 }
}
