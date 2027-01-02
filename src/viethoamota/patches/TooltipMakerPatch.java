package viethoamota.patches;

import com.fs.starfarer.api.ui.TooltipMakerAPI;
import patchlib.api.context.BeforeContext;
import patchlib.api.match.ClassMatch;
import patchlib.api.match.MethodMatch;
import patchlib.api.patch.Before;
import patchlib.api.patch.Patch;
import viethoamota.VietHoaTranslator;

@Patch(target = @ClassMatch(subtype = TooltipMakerAPI.class))
public class TooltipMakerPatch {

    @Before(target = @MethodMatch(methodName = "addPara"))
    public static void beforeAddPara(BeforeContext context) {
        translateArg0(context);
    }

    @Before(target = @MethodMatch(methodName = "addParaWithMarkup"))
    public static void beforeAddParaWithMarkup(BeforeContext context) {
        translateArg0(context);
    }

    @Before(target = @MethodMatch(methodName = "addTitle"))
    public static void beforeAddTitle(BeforeContext context) {
        translateArg0(context);
    }

    @Before(target = @MethodMatch(methodName = "addSectionHeading"))
    public static void beforeAddSectionHeading(BeforeContext context) {
        translateArg0(context);
    }

    @Before(target = @MethodMatch(methodName = "addLabelledValue"))
    public static void beforeAddLabelledValue(BeforeContext context) {
        translateArg0(context);
    }

    @Before(target = @MethodMatch(methodName = "addButton"))
    public static void beforeAddButton(BeforeContext context) {
        translateArg0(context);
    }

    @Before(target = @MethodMatch(methodName = "addAreaCheckbox"))
    public static void beforeAddAreaCheckbox(BeforeContext context) {
        translateArg0(context);
    }

    private static void translateArg0(BeforeContext context) {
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
