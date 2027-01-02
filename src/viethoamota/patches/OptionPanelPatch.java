package viethoamota.patches;

import com.fs.starfarer.api.campaign.OptionPanelAPI;
import patchlib.api.context.BeforeContext;
import patchlib.api.match.ClassMatch;
import patchlib.api.match.MethodMatch;
import patchlib.api.patch.Before;
import patchlib.api.patch.Patch;
import viethoamota.VietHoaTranslator;

import java.awt.Color;

@Patch(target = @ClassMatch(subtype = OptionPanelAPI.class))
public class OptionPanelPatch {

    @Before(target = @MethodMatch(
            methodName = "addOption",
            parameterTypes = {String.class, Object.class, Color.class, String.class}))
    public static void beforeAddOption(BeforeContext context) {
        try {
            translateArg(context, 0);
            translateArg(context, 3);
        } catch (Throwable ignored) {
        }
    }

    @Before(target = @MethodMatch(
            methodName = "setOptionText",
            parameterTypes = {String.class, Object.class}))
    public static void beforeSetOptionText(BeforeContext context) {
        try {
            translateArg(context, 0);
        } catch (Throwable ignored) {
        }
    }

    @Before(target = @MethodMatch(
            methodName = "setTooltip",
            parameterTypes = {Object.class, String.class}))
    public static void beforeSetTooltip(BeforeContext context) {
        try {
            translateArg(context, 1);
        } catch (Throwable ignored) {
        }
    }

    @Before(target = @MethodMatch(
            methodName = "addOptionConfirmation",
            parameterTypes = {Object.class, String.class, String.class, String.class}))
    public static void beforeAddOptionConfirmation(BeforeContext context) {
        try {
            translateArg(context, 1);
            translateArg(context, 2);
            translateArg(context, 3);
        } catch (Throwable ignored) {
        }
    }

    private static void translateArg(BeforeContext context, int idx) {
        Object arg = context.getArg(idx);
        if (arg instanceof String) {
            String orig = (String) arg;
            String tr = VietHoaTranslator.translateRich(orig);
            if (tr != orig) {
                context.setArg(idx, tr);
            }
        }
    }
}
