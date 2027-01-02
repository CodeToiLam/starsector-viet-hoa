package viethoamota.patches;

import com.fs.starfarer.api.campaign.TextPanelAPI;
import patchlib.api.context.BeforeContext;
import patchlib.api.match.ClassMatch;
import patchlib.api.match.MethodMatch;
import patchlib.api.patch.Before;
import patchlib.api.patch.Patch;
import viethoamota.VietHoaTranslator;

@Patch(target = @ClassMatch(subtype = TextPanelAPI.class))
public class TextPanelPatch {

    @Before(target = @MethodMatch(methodName = "addPara"))
    public static void beforeAddPara(BeforeContext context) {
        translateFirstString(context);
    }

    @Before(target = @MethodMatch(methodName = "addParagraph"))
    public static void beforeAddParagraph(BeforeContext context) {
        translateFirstString(context);
    }

    @Before(target = @MethodMatch(methodName = "appendToLastParagraph"))
    public static void beforeAppendToLastParagraph(BeforeContext context) {
        try {
            Object[] args = context.getArgs();
            if (args == null) {
                return;
            }
            if (args.length == 1 && args[0] instanceof String) {
                String orig = (String) args[0];
                String tr = VietHoaTranslator.translateRich(orig);
                if (tr != orig) {
                    context.setArg(0, tr);
                }
            } else if (args.length == 2 && args[1] instanceof String) {
                String orig = (String) args[1];
                String tr = VietHoaTranslator.translateRich(orig);
                if (tr != orig) {
                    context.setArg(1, tr);
                }
            }
        } catch (Throwable ignored) {
        }
    }

    private static void translateFirstString(BeforeContext context) {
        try {
            Object[] args = context.getArgs();
            if (args != null && args.length > 0 && args[0] instanceof String) {
                String orig = (String) args[0];
                String tr = VietHoaTranslator.translateRich(orig);
                if (tr != orig) {
                    context.setArg(0, tr);
                }
            }
        } catch (Throwable ignored) {
        }
    }
}
