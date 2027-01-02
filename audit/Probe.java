package teste;
import java.io.*;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import java.util.zip.*;
import java.nio.file.*;
import java.util.*;
import net.minecraft.server.*;
import net.minecraft.commands.Commands;
import net.minecraft.core.registries.Registries;
import net.minecraft.util.Util;
import net.minecraft.server.permissions.LevelBasedPermissionSet;
import net.minecraft.SharedConstants;
import net.minecraft.server.Bootstrap;
import net.minecraft.server.packs.repository.ServerPacksSource;
import net.minecraft.world.level.storage.LevelStorageSource;
import net.minecraft.gametest.framework.GameTestServer;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.chunk.status.ChunkStatus;
public class Probe {
 public static void main(String...args) throws Exception {
 try{
 SharedConstants.tryDetectVersion(); Bootstrap.bootStrap();
 var access=LevelStorageSource.createDefault(Path.of(".")).createAccess(args[0]);
 var repo=ServerPacksSource.createPackRepository(access);
 var tag=access.getUnfixedDataTagWithFallback();
 var cfg=new WorldLoader.InitConfig(new WorldLoader.PackConfig(repo,LevelStorageSource.readDataConfig(tag),false,false),Commands.CommandSelection.DEDICATED,LevelBasedPermissionSet.OWNER);
 WorldStem stem=Util.blockUntilDone(ex->WorldLoader.load(cfg,ctx->{
 var data=LevelStorageSource.getLevelDataAndDimensions(access,tag,ctx.dataConfiguration(),ctx.datapackDimensions().lookupOrThrow(Registries.LEVEL_STEM),ctx.datapackWorldRegistries());
 return new WorldLoader.DataLoadOutput<>(data.worldDataAndGenSettings(),data.dimensions().dimensionsRegistryAccess());
 },WorldStem::new,Util.backgroundExecutor(),ex)).get();
 var ctor=GameTestServer.class.getDeclaredConstructors()[0];ctor.setAccessible(true);
 var server=(GameTestServer)ctor.newInstance(Thread.currentThread(),access,repo,stem,Optional.empty(),false,1);
 var init=GameTestServer.class.getDeclaredMethod("initServer");init.setAccessible(true);init.invoke(server);
 var lvl=server.overworld();var source=lvl.getChunkSource();
 System.out.println("SEED "+lvl.getSeed());
 if(lvl.getSeed()!=Long.getLong("anel.expectedSeed",26427022L))throw new IllegalStateException("seed");
 Path dir=Path.of(args[1]);Files.createDirectories(dir);
 var types=Arrays.stream(Heightmap.Types.values()).filter(t->t.keepAfterWorldgen()).toList();
 try(var out=Files.newBufferedWriter(dir.resolve("states.txt"))){
 for(var b:BuiltInRegistries.BLOCK)for(var state:b.getStateDefinition().getPossibleStates()){
 int id=Block.getId(state); if(id<0||id>=65536)throw new IllegalStateException("id");
 var f=state.getFluidState();
 int cat=state.isAir()?0:b==Blocks.ICE||b==Blocks.PACKED_ICE||b==Blocks.BLUE_ICE?4:
 !f.isEmpty()&&f.is(net.minecraft.tags.FluidTags.WATER)?(f.isSource()?2:3):1;
 out.write(id+" "+cat+" "+BuiltInRegistries.BLOCK.getKey(b).getPath()+" "+state+"\n");
 }}
 int count=0,errors=0;long start=System.nanoTime();
 var future=source.getClass().getDeclaredMethod("getChunkFutureMainThread",int.class,int.class,ChunkStatus.class,boolean.class);future.setAccessible(true);
 var status=Boolean.getBoolean("anel.terrainOnly")?ChunkStatus.TERRAIN:ChunkStatus.FULL;
 try(var height=new PrintWriter(dir.resolve("height.tsv").toFile());
 var structures=new PrintWriter(dir.resolve("starts.tsv").toFile())){
 var registry=lvl.registryAccess().lookupOrThrow(Registries.STRUCTURE);
 var biome=lvl.registryAccess().lookupOrThrow(Registries.BIOME);
 try(var names=new PrintWriter(dir.resolve("biomes.txt").toFile())){for(var b:biome)names.println(biome.getId(b)+" "+biome.getKey(b));}
 var resolver=source.getGenerator().getBiomeSource().createUncachedResolver(source.randomState());
 boolean sea=Boolean.getBoolean("anel.seaCounts");
 int step=Integer.parseInt(args[2]);
 if(Math.abs(step)!=1)throw new IllegalArgumentException();
 for(int a=3;a<args.length;a++){
 int[] r=Arrays.stream(args[a].split(",")).mapToInt(Integer::parseInt).toArray();
 for(int z=step>0?r[1]:r[3];z>=r[1]&&z<=r[3];z+=step){
 int first=step>0?r[0]:r[2];
 for(int x=first;x>=r[0]&&x<=r[2];x+=step)future.invoke(source,x,z,status,true);
 for(int x=first;x>=r[0]&&x<=r[2];x+=step){
 var c=source.getChunk(x,z,status,true);
 for(var e:c.getAllStarts().entrySet())if(!e.getValue().getPieces().isEmpty()){
 var st=e.getValue();structures.println(x+" "+z+" "+registry.getKey(e.getKey()).getPath()+" "+st.getPieces().size()+" "+st.getBoundingBox());}
 if(status==ChunkStatus.FULL)for(var t:types){
 var h=c.getHeightmap(t);
 for(int j=0;j<16;j++)for(int i=0;i<16;i++){
 int k=319;
 while(k>=-64&&!t.isOpaque().test(c.getSection((k+64)>>4).getBlockState(i,k&15,j)))k--;
 if(h.getHighestTaken(i,j)!=k){errors++;height.println((16*x+i)+" "+(16*z+j)+" "+t+" "+h.getHighestTaken(i,j)+" "+k);}
 }}
 if(sea){
   // Count every block of the offshore belt inside the requested square, including boundary chunks.
   int[] profile=new int[100];int columns=0;
   for(int j=0;j<16;j++)for(int i=0;i<16;i++){
      if(Math.max(Math.abs(16*x+i),Math.abs(16*z+j))>2040)continue;
      columns++;
      for(int y=10;y<110;y++)if(c.getSection(y>>4).getBlockState(i,y&15,j).isAir())profile[y-10]++;
   }
   structures.print("PROFILE "+x+" "+z+" "+columns);
   for(int total:profile)structures.print(" "+total);
   structures.println();
 }else try(var out=new DataOutputStream(new BufferedOutputStream(new DeflaterOutputStream(Files.newOutputStream(dir.resolve(x+"_"+z+".bin")),new Deflater(1),65536),65536))){
 for(int s=0;s<24;s++){
 var sec=c.getSection(s);

 for(int y=0;y<16;y++)for(int j=0;j<16;j++)for(int i=0;i<16;i++)out.writeShort(Block.getId(sec.getBlockState(i,y,j)));
 }
 for(int s=0;s<24;s++)for(int y=0;y<16;y+=4)for(int j=0;j<16;j+=4)for(int i=0;i<16;i+=4)
 out.writeShort(biome.getId(c.getSection(s).getBiome(i,y,j).value()));
 if(Boolean.getBoolean("anel.audit")){
 for(int q=-16;q<80;q++)for(int j=0;j<4;j++)for(int i=0;i<4;i++)
 out.writeShort(biome.getId(resolver.getNoiseBiome(4*x+i,q,4*z+j).value()));
 for(int s=0;s<24;s++)for(int y=0;y<16;y++)for(int j=0;j<16;j++)for(int i=0;i<16;i++)
 out.writeShort(biome.getId(c.getSection(s).getBiome(i,y,j).value()));
 }
 }count++;
 }
 height.flush();structures.flush();
 source.tick(()->true,false);
 System.out.println("row "+z+" count "+count+" "+((System.nanoTime()-start)/1e9)+"s loaded "+source.getLoadedChunksCount()+" errors "+errors);
 }}
 }
 if(Boolean.getBoolean("anel.export"))source.save(true);
 System.exit(errors==0?0:1);
 }catch(Throwable e){e.printStackTrace();System.exit(1);}
 }
}
