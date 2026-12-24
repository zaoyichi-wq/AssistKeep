package dev.assistkeep.guard;
import android.os.Build;
import android.content.Intent;
import android.service.quicksettings.*;
public final class AssistTile extends TileService {
    @Override public void onStartListening() {
        Tile t=getQsTile();
        if(t==null) return;
        Policy.State state=Guard.inspect(this).state();
        t.setState(state==Policy.State.OK ? Tile.STATE_ACTIVE : Tile.STATE_INACTIVE);
        t.setSubtitle(Guard.label(state));
        t.updateTile();
    }
    @Override public void onClick() {
        unlockAndRun(() -> {
            if(Build.VERSION.SDK_INT>=34) startActivityAndCollapse(Guard.panel(this));
            else startActivityAndCollapse(new Intent(this,StatusActivity.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
        });
    }
}
