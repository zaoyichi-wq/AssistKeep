package dev.assistkeep.guard;

import android.os.Binder;
import android.os.Parcel;
import java.io.*;
import java.util.concurrent.TimeUnit;

/** Non-daemon Shizuku UserService. No command strings cross the Binder boundary. */
public final class ShellService extends Binder {
    static final String NAME="dev.assistkeep.guard.Mobile";
    public ShellService() {}
    private static boolean owner(int uid) throws Exception {
        if(android.os.Process.myUid()!=2000 || uid<10000 || uid>=100000) return false;
        Process p=new ProcessBuilder("/system/bin/pm","list","packages","-U","--user","0","dev.assistkeep.guard").start();
        try(BufferedReader r=new BufferedReader(new InputStreamReader(p.getInputStream()))){
            String line;
            while((line=r.readLine())!=null)
                if(("package:dev.assistkeep.guard uid:"+uid).equals(line)) return true;
            return false;
        }finally{p.destroy();}
    }
    @Override protected synchronized boolean onTransact(int code,Parcel in,Parcel out,int flags)
            throws android.os.RemoteException {
        if(code==16777115){System.exit(0);return true;}
        if(code!=FIRST_CALL_TRANSACTION || out==null)return super.onTransact(code,in,out,flags);
        in.enforceInterface(NAME);
        String result="DENIED";
        try{
            if(owner(getCallingUid())){
                String body=Mobile.script(in.readString(),in.readString());
                Process p=new ProcessBuilder("/system/bin/sh","-c",body).redirectErrorStream(true).start();
                try{
                    if(p.waitFor(25,TimeUnit.SECONDS))result=Mobile.read(p.getInputStream());
                }finally{p.destroy();}
            }
        }catch(Exception e){result="ERROR";}
        out.writeNoException();out.writeString(result);return true;
    }
}
