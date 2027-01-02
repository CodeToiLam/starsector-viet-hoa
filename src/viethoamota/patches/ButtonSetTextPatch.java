package viethoamota.patches;

import com.fs.starfarer.api.ui.ButtonAPI;
import patchlib.api.context.BeforeContext;
import patchlib.api.match.ClassMatch;
import patchlib.api.match.MethodMatch;
import patchlib.api.patch.Before;
import patchlib.api.patch.Patch;
import viethoamota.VietHoaTranslator;

@Patch(target = @ClassMatch(subtype = ButtonAPI.class))
public class ButtonSetTextPatch {

    @Before(target = @MethodMatch(methodName = "setText", parameterTypes = {String.class}))
    public static void beforeSetText(BeforeContext context) {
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
