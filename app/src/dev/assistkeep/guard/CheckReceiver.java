package dev.assistkeep.guard;
import android.content.*;
import android.os.Build;
public final class CheckReceiver extends BroadcastReceiver {
    @Override public void onReceive(Context c, Intent i) {
        String action=i.getAction();
        if (!Intent.ACTION_BOOT_COMPLETED.equals(action) && !Intent.ACTION_MY_PACKAGE_REPLACED.equals(action)) return;
        if (!"HONOR".equalsIgnoreCase(Build.MANUFACTURER) || !"BKQ-AN10".equals(Build.MODEL)) return;
        final Context app=c.getApplicationContext();
        final PendingResult pending=goAsync();
        new Thread(() -> {
            try {
                Guard.run(app,Intent.ACTION_BOOT_COMPLETED.equals(action)?"开机":"工具更新",Guard.auto(app));
            } finally { pending.finish(); }
        },"AssistKeep-check").start();
    }
}
