package dev.assistkeep.guard;

import android.app.Activity;
import android.app.KeyguardManager;
import android.os.Build;
import android.os.Bundle;
import android.os.PowerManager;
import android.view.WindowManager;

/** A short foreground request to Android's current assistant. No app or component input. */
public final class LongPressActivity extends Activity {
    private boolean requested;
    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        if (state!=null || !ready()) { finish(); return; }
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE);
        getWindow().getDecorView().postDelayed(this::finish,2000);
    }
    private boolean ready() {
        KeyguardManager keyguard=getSystemService(KeyguardManager.class);
        return Policy.colorKey(Build.MANUFACTURER,Build.MODEL,Build.VERSION.SDK_INT)
            && Guard.prefs(this).getBoolean("allowPress",true)
            && getSystemService(PowerManager.class).isInteractive()
            && !keyguard.isKeyguardLocked() && !keyguard.isDeviceLocked();
    }
    @Override public void onWindowFocusChanged(boolean focus) {
        super.onWindowFocusChanged(focus);
        if(!focus || requested || isFinishing()) return;
        requested=true;
        try {
            Policy.Snapshot s=Guard.inspect(this);
            if (!s.canShow(ready()) || !showAssist(new Bundle())) { finish();return; }
            getWindow().getDecorView().postDelayed(this::finish,750);
        } catch(RuntimeException ignored) {
            finish();
        }
    }
}
