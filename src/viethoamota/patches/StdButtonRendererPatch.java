package viethoamota.patches;

import patchlib.api.context.BeforeContext;
import patchlib.api.match.ClassMatch;
import patchlib.api.match.MethodMatch;
import patchlib.api.match.MethodType;
import patchlib.api.patch.Before;
import patchlib.api.patch.Patch;
import viethoamota.VietHoaTranslator;

import java.awt.Color;

@Patch(target = @ClassMatch(typeName = "com.fs.starfarer.ui.t"))
public class StdButtonRendererPatch {

    @Before(target = @MethodMatch(
            methodType = MethodType.CONSTRUCTOR,
            parameterTypes = {String.class, String.class, Color.class, Color.class}))
    public static void beforeConstructor(BeforeContext context) {
        try {
            Object arg0 = context.getArg(0);
            if (arg0 instanceof String) {
                String orig = (String) arg0;
                String tr = VietHoaTranslator.translate(orig);
                if (tr != orig) {
                    context.setArg(0, tr);
                }
            }
        } catch (Throwable ignored) {
        }
    }
}
