package dev.assistkeep.guard;

import android.content.*;
import android.os.*;
import java.util.concurrent.*;
import rikka.shizuku.Shizuku;

final class ShizukuLink implements ServiceConnection {
    private final CompletableFuture<IBinder> active=new CompletableFuture<>();
    @Override public void onServiceConnected(ComponentName n,IBinder b){ active.complete(b); }
    @Override public void onServiceDisconnected(ComponentName n){ active.cancel(false); }

    String run(Context c,String op,String target) throws Exception {
        if (!Shizuku.pingBinder() || Shizuku.checkSelfPermission()!=0 || Shizuku.getUid()!=2000)
            return "DENIED";
        Shizuku.UserServiceArgs args=new Shizuku.UserServiceArgs(new ComponentName(c,ShellService.class))
            .daemon(false).processNameSuffix("mobile").version(10302);
        Parcel in=Parcel.obtain(),out=Parcel.obtain();
        try{
            Shizuku.bindUserService(args,this);
            IBinder service=active.get(12,TimeUnit.SECONDS);
            in.writeInterfaceToken(ShellService.NAME);
            in.writeString(op);in.writeString(target);
            if(!service.transact(IBinder.FIRST_CALL_TRANSACTION,in,out,0))return "ERROR";
            out.readException();
            return out.readString();
        } finally {
            in.recycle(); out.recycle();
            try{ Shizuku.unbindUserService(args,this,true); }catch(RuntimeException ignored){}
        }
    }
}
