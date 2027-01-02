package viethoamota.patches;

import patchlib.api.context.MethodCallContext;
import patchlib.api.match.ClassMatch;
import patchlib.api.match.MethodMatch;
import patchlib.api.patch.Patch;
import patchlib.api.patch.RedirectMethodCall;

@Patch(target = @ClassMatch(typeName = "com.fs.starfarer.coreui.O00o"))
public class FleetMemberWidgetPatch {

    private static final String SUFFIX_PLURAL = " ordnance points left";
    private static final String SUFFIX_SINGULAR = " ordnance point left";

    @RedirectMethodCall(
            target = @MethodMatch(methodName = "o00000", parameterCount = 6),
            owner = @ClassMatch(typeName = "com.fs.graphics.A.Object"),
            call = @MethodMatch(methodName = "Object", parameterTypes = {String.class})
    )
    public static void redirectSetText(MethodCallContext context) {
        try {
            Object arg0 = context.getCallArg(0);
            if (arg0 instanceof String) {
                String txt = (String) arg0;
                int cut = -1;
                if (txt.endsWith(SUFFIX_PLURAL)) {
                    cut = txt.length() - SUFFIX_PLURAL.length();
                } else if (txt.endsWith(SUFFIX_SINGULAR)) {
                    cut = txt.length() - SUFFIX_SINGULAR.length();
                }
                if (cut > 0) {
                    context.setCallArg(0, "Còn " + txt.substring(0, cut).trim() + " điểm OP");
                }
            }
        } catch (Throwable ignored) {
        }
        context.call();
    }
}
