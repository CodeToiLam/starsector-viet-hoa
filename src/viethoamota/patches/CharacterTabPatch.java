package viethoamota.patches;

import patchlib.api.context.MethodCallContext;
import patchlib.api.match.ClassMatch;
import patchlib.api.match.MethodMatch;
import patchlib.api.patch.Patch;
import patchlib.api.patch.RedirectMethodCall;
import viethoamota.VietHoaTranslator;

@Patch(target = @ClassMatch(typeName = "com.fs.starfarer.ui.newui.returnsuper"))
public class CharacterTabPatch {

    private static final String EN_CHAR = "Character";
    private static final String EN_CHAR_PLUS = "Character +";

    @RedirectMethodCall(
            target = @MethodMatch(methodName = "advanceImpl", parameterTypes = {float.class}),
            owner = @ClassMatch(typeName = "com.fs.graphics.A.Object"),
            call = @MethodMatch(methodName = "Object", parameterTypes = {String.class})
    )
    public static void redirectSetText(MethodCallContext context) {
        try {
            Object arg0 = context.getCallArg(0);
            if (arg0 instanceof String) {
                String txt = (String) arg0;
                if (EN_CHAR.equals(txt)) {
                    String tr = VietHoaTranslator.translate(EN_CHAR);
                    if (tr != null) {
                        context.setCallArg(0, tr);
                    }
                } else if (EN_CHAR_PLUS.equals(txt)) {
                    String tr = VietHoaTranslator.translate(EN_CHAR_PLUS);
                    if (tr != null) {
                        context.setCallArg(0, tr);
                    }
                }
            }
        } catch (Throwable ignored) {
        }
        context.call();
    }
}
