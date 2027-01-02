package viethoamota.patches;

import com.fs.starfarer.api.ui.LabelAPI;
import com.fs.starfarer.api.ui.TextFieldAPI;
import patchlib.api.context.BeforeContext;
import patchlib.api.match.ClassMatch;
import patchlib.api.match.MethodMatch;
import patchlib.api.match.MethodType;
import patchlib.api.patch.Before;
import patchlib.api.patch.Patch;
import viethoamota.VietHoaTranslator;

import java.lang.invoke.MethodHandle;
import java.lang.invoke.MethodHandles;
import java.lang.reflect.Method;

@Patch(target = @ClassMatch(subtype = LabelAPI.class))
public class LabelPatch {

    private static final MethodHandle NO_METHOD;

    static {
        try {
            NO_METHOD = MethodHandles.lookup().unreflect(
                    LabelPatch.class.getDeclaredMethod("noParentSentinel"));
        } catch (Throwable t) {
            throw new ExceptionInInitializerError(t);
        }
    }

    @SuppressWarnings("unused")
    private static Object noParentSentinel() {
        return null;
    }

    private static final ClassValue<MethodHandle> GET_PARENT_CACHE = new ClassValue<MethodHandle>() {
        @Override
        protected MethodHandle computeValue(Class<?> type) {
            try {
                Method m = type.getMethod("getParent");
                m.setAccessible(true);
                return MethodHandles.lookup().unreflect(m);
            } catch (Throwable ignored) {
                return NO_METHOD;
            }
        }
    };

    @Before(target = @MethodMatch(methodType = MethodType.CONSTRUCTOR))
    public static void beforeConstructor(BeforeContext context) {
        try {
            Object[] args = context.getArgs();
            if (args != null && args.length > 0 && args[0] instanceof String) {
                String orig = (String) args[0];
                String tr = VietHoaTranslator.translate(orig);
                if (tr != orig) {
                    context.setArg(0, tr);
                }
            }
        } catch (Throwable ignored) {
        }
    }

    @Before(target = @MethodMatch(methodName = "setText", parameterTypes = {String.class}))
    public static void beforeSetText(BeforeContext context) {
        try {
            Object arg0 = context.getArg(0);
            if (!(arg0 instanceof String)) {
                return;
            }
            String orig = (String) arg0;
            String tr = VietHoaTranslator.translate(orig);
            if (tr == orig) {
                return;
            }
            Object self = context.getSelf();
            if (self != null) {
                MethodHandle mh = GET_PARENT_CACHE.get(self.getClass());
                if (mh != NO_METHOD) {
                    Object parent = mh.invoke(self);
                    if (parent instanceof TextFieldAPI) {
                        return;
                    }
                }
            }
            context.setArg(0, tr);
        } catch (Throwable ignored) {
        }
    }
}
