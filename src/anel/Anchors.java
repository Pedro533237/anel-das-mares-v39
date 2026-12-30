package anel;
import java.util.*;
import java.io.*;
import net.minecraft.core.RegistryAccess;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.*;
import net.minecraft.resources.Identifier;
import net.minecraft.world.level.*;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.levelgen.structure.StructureStart;
import net.minecraft.world.level.levelgen.structure.pieces.StructurePieceSerializationContext;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplateManager;

public final class Anchors {
    record Start(String name,int count){}
    private static final Map<ChunkPos,Start> starts=new HashMap<>();
    static {
        for(String line:Plan.lines("starts.txt")){
            String[] a=line.split(" ");
            var pos=new ChunkPos(Integer.parseInt(a[0])>>4,Integer.parseInt(a[1])>>4);
            if(starts.put(pos,new Start(a[2],Integer.parseInt(a[3])))!=null)throw new IllegalStateException("duplicate "+pos);
        }
        if(starts.size()!=55)throw new IllegalStateException("starts");
    }
    public static boolean fixed(ChunkPos p){return starts.containsKey(p);}
    public static boolean place(RegistryAccess reg,StructureManager mgr,ChunkAccess c,StructureTemplateManager tm){
        var pos=c.getPos();
        int x=pos.getMinBlockX(),z=pos.getMinBlockZ();
        var entry=starts.get(pos);
        if(entry==null)return Plan.inside(x,z);
        try(var stream=Plan.open(x+"_"+z+".nbt")){
            var tag=NbtIo.readCompressed(stream,NbtAccounter.unlimitedHeap());
            var type=reg.lookupOrThrow(Registries.STRUCTURE).get(Identifier.withDefaultNamespace(entry.name())).orElseThrow().value();
            var start=StructureStart.load(new StructurePieceSerializationContext(reg,tm),tag,Plan.SEED,type);
            if(start==null||!pos.equals(start.getChunkPos())||start.getPieces().size()!=entry.count())throw new IllegalStateException("structure "+pos);
            mgr.setStartForStructure(type,start,c);
            return true;
        }catch(IOException e){throw new UncheckedIOException(e);}
    }
}
