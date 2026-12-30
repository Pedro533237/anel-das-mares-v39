package teste.mixin;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;
@Mixin(net.minecraft.server.Main.class)
abstract class Launch {
    @Inject(method="main",at=@At("HEAD"),cancellable=true)
    private static void inspect(String[] args,CallbackInfo ci) throws Exception {
        if(!Boolean.getBoolean("anel.audit"))throw new IllegalStateException("Audit-only jar");
        ci.cancel();
        String raw=System.getProperty("anel.args");
        if(raw==null||raw.isBlank())throw new IllegalStateException("Missing -Danel.args");
        teste.Probe.main(raw.indexOf('\t')>=0?raw.split("\t"):raw.trim().split("\\s+"));
    }
}
