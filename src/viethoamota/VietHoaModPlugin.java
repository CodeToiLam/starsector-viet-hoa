package viethoamota;

import com.fs.starfarer.api.BaseModPlugin;
import com.fs.starfarer.api.Global;
import org.apache.log4j.Logger;

public class VietHoaModPlugin extends BaseModPlugin {

    private static final Logger log = Global.getLogger(VietHoaModPlugin.class);

    @Override
    public void onApplicationLoad() {
        VietHoaTranslator.init();
        log.info("[VietHoaMoTa] Active with "
                + VietHoaTranslator.getExactCount() + " UI exact, "
                + VietHoaTranslator.getPatternCount() + " UI patterns, "
                + VietHoaTranslator.getRichExactCount() + " Java exact, "
                + VietHoaTranslator.getRichPatternCount() + " Java patterns.");
    }
}
